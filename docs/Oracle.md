# Using Sui with Oracle

Sui connects to Oracle Database through Oracle's JDBC **thin** driver. You do
not need an Oracle client installation. Sui does not include the driver, so you
add its JAR once.

## 1. What you need

Ask your database administrator for:

- The **host name** and **port** (usually `1521`)
- The **service name** or **SID** of the database (see section 4)
- A **user** and **password**

## 2. Download the driver

Open [Oracle JDBC on Maven Central](https://repo1.maven.org/maven2/com/oracle/database/jdbc/)
and choose the folder that matches the Java version running Sui. Then open the
folder for the latest version and download the JAR.

| Java version running Sui | Folder | File |
|---|---|---|
| Java 8 or later | `ojdbc8` | `ojdbc8-<version>.jar` |
| Java 11 or later | `ojdbc11` | `ojdbc11-<version>.jar` |
| Java 17 or later | `ojdbc17` | `ojdbc17-<version>.jar` |

Use only one of them. If you are unsure, `ojdbc8` works with all of these Java
versions.

## 3. Add the driver in Sui

1. Open **File → Connection Manager…**.
2. Click **New**, enter an alias such as `Oracle-Dev`, and choose one of these in
   the **Driver** list:
   - **Oracle-Service** if you have a service name (most databases)
   - **Oracle-Thin** if you have a SID
   - **Oracle-TNS** if you have a TNS alias or a wallet (see section 5)
3. On the **Driver / JAR** tab, select the Oracle row, click **Browse JAR…**,
   choose the JAR, then click **Reload JARs**. Confirm that the status is green.

The driver class is `oracle.jdbc.driver.OracleDriver`. Keep the JAR in the same
place; Sui loads it from there every time. All three driver choices share the same
JAR.

## 4. Configure the connection

An Oracle database is identified by a **service name** or by a **SID**. They are
often different, and the URL is written differently for each. Most current
databases, including all pluggable databases (PDBs), use a service name. If you
have a connection string like `host:1521/name`, then `name` is a service name.

### With a service name (driver Oracle-Service)

| Field | Example |
|---|---|
| **Server** | `dbhost.example.com` |
| **Port** | `1521` |
| **Service name** | `sales.example.com` |

Sui builds this URL:

```text
jdbc:oracle:thin:@//dbhost.example.com:1521/sales.example.com
```

### With a SID (driver Oracle-Thin)

| Field | Example |
|---|---|
| **Server** | `dbhost.example.com` |
| **Port** | `1521` |
| **SID** | `ORCL` |

Sui builds this URL:

```text
jdbc:oracle:thin:@dbhost.example.com:1521:ORCL
```

### User, password and test

Enter **User** and **Password**, then click **Test Connection**. A green message
with the database product and version confirms that it works. Click **Save**.

Passwords are not saved unless you enable **Auto-login**; see
[Credential Handling](CredentialHandling.md).

## 5. TNS aliases and wallets

Skip this section if you connected with a service name or SID above.

### TNS alias

A TNS alias is a short name for a connection, defined in a file called
`tnsnames.ora`.

1. On the **JDBC Properties** tab, add the folder that contains `tnsnames.ora`:

   | Key | Value |
   |---|---|
   | `jdbc:oracle.oracle.net.tns_admin` | `C:/oracle/network/admin` |

   The word `oracle` appears twice on purpose: the first is part of the URL, the
   second is part of the property name.
2. On the **Connection** tab, choose the driver **Oracle-TNS** and enter the
   alias, such as `SALES`, in the **TNS alias** field.
3. Click **Apply**, so that the new property is used, then **Test Connection**.
   When it works, click **Save**.

Sui builds this URL:

```text
jdbc:oracle:thin:@SALES
```

### Wallet (for example Oracle Autonomous Database)

A wallet is a folder of files that the driver uses to make an encrypted
connection. For Autonomous Database, you download it as a ZIP file from the
Oracle Cloud console.

1. Unzip the wallet to its own folder, such as `C:/oracle/wallet_mydb`. It
   contains `tnsnames.ora`, `cwallet.sso` and `ojdbc.properties`, among others.
2. Download `oraclepki-<version>.jar` from
   [Maven Central](https://repo1.maven.org/maven2/com/oracle/database/security/oraclepki/),
   in the same version as your driver JAR. The driver needs it to read
   `cwallet.sso`.
3. Put the driver JAR and the `oraclepki` JAR in a folder of their own. On the
   **Driver / JAR** tab, enter that folder with `*.jar` as the path, such as
   `C:/drivers/oracle/*.jar`, and click **Reload JARs**. If the Oracle driver
   was already loaded, save and restart Sui so that it finds the new JAR.
4. On the **JDBC Properties** tab, add the wallet folder:

   | Key | Value |
   |---|---|
   | `jdbc:oracle:thin:@mydb.oracle.net.tns_admin` | `C:/oracle/wallet_mydb` |

   This applies to every alias that starts with `mydb`, such as `mydb_high` and
   `mydb_low`, so each database can have its own wallet.
5. On the **Connection** tab, choose **Oracle-TNS** and enter an alias from the
   wallet's `tnsnames.ora`, such as `mydb_high`. Enter your database user and
   password as usual. Click **Apply** before **Test Connection**.

If the wallet is not in the same folder as `tnsnames.ora`, also add
`oracle.net.wallet_location` in the same way, with the wallet folder as value.

Keep the wallet folder private. Anyone who has the files can use them to reach
the database, although they still need a user and password.

## 6. Certificates and encryption

Skip this section if your DBA has not asked you to use an encrypted (TLS)
connection. If you have an Oracle wallet, it already contains the certificates:
follow section 5 instead.

### Step 1: Turn on encryption

Encryption is turned on in the URL, and usually uses a different port (often
`2484`). Ask your DBA which one. Choose the driver **Oracle-TNS** and type this
in the **TNS alias** field:

```text
tcps://dbhost.example.com:2484/sales.example.com
```

If you use a real TNS alias, its entry in `tnsnames.ora` must contain
`(PROTOCOL=TCPS)`.

### Step 2: Trust the server's certificate

The driver must trust the authority that issued the database server's
certificate. Add the settings on the **JDBC Properties** tab, then click
**Apply** before **Test Connection**.

**Nothing to add** if the certificate comes from a public authority. The driver
then uses the list that comes with Java.

**Windows certificate store.** Use this if your company has its own certificate
authority and its certificate is installed in Windows, which is common on
company computers. It is the same list that Edge and Chrome use:

| Key | Value |
|---|---|
| `jdbc:oracle.javax.net.ssl.trustStoreType` | `Windows-ROOT` |

Restart Sui if certificates are added to Windows while it is running.

**Your own truststore file.** Use this on Linux and macOS, or if the certificate
is not installed in Windows:

| Key | Value |
|---|---|
| `jdbc:oracle.javax.net.ssl.trustStore` | `C:/certs/company.p12` |
| `jdbc:oracle.javax.net.ssl.trustStoreType` | `PKCS12` |
| `jdbc:oracle.javax.net.ssl.trustStorePassword` | The password of the file |

Create the file from a certificate with Java's `keytool`:

```text
keytool -importcert -alias company-ca -file company-ca.cer -keystore company.p12 -storetype PKCS12
```

### Step 3: Client certificate (only if required)

Some servers also require a certificate from you. Add `keyStore`,
`keyStoreType` and `keyStorePassword` in the same way as the truststore
settings above, for example `jdbc:oracle.javax.net.ssl.keyStore`.

> **Security note:** Passwords in **JDBC Properties** are stored as plain text in
> `SuiConnPref.pro`.

## 7. Run a query

Select the connection in Sui's URL dropdown, connect, and run:

```sql
SELECT USER, SYS_CONTEXT('USERENV', 'SERVICE_NAME') AS SERVICE, SYSDATE FROM DUAL;
```

### Looking up tables, columns and views

Put the cursor on a table or view name in the editor and press:

| Key | Shows |
|---|---|
| **F6** | Columns: type, length, decimals, nullable, primary key, comment and default value |
| **F7** | Table space, number of rows, size in bytes and storage settings |
| **F8** | The definition of a view. For Oracle's own views `TEXT` may be empty (`?`); read `TEXT_VC` instead, which holds at most 4000 bytes. Requires Oracle 12.2 or later |

The same choices are in the right-click menu of the SQL Object Tree. You can
write `HR.EMPLOYEES` or just `EMPLOYEES`. Without a schema, Sui looks in the
schema of the user you are connected as, and does not follow synonyms.

In F7, the row count and size come from the last time statistics were gathered
(see `LAST_ANALYZED`), so they can be out of date or empty. The table space is
empty for partitioned, temporary and index-organized tables.

To list the tables in a schema:

```sql
SELECT TABLE_NAME, NUM_ROWS, LAST_ANALYZED
FROM ALL_TABLES
WHERE OWNER = 'HR'
ORDER BY TABLE_NAME;
```

Oracle stores names in uppercase unless they were created in quotes.

## Good to know

- **Default schema:** Sui opens a new connection for each run, so session
  settings do not carry over. Run the setting together with the query:

  ```sql
  ALTER SESSION SET CURRENT_SCHEMA = HR;
  SELECT * FROM EMPLOYEES;
  ```

  Sui may ask you to confirm a change after the first statement. Press **OK**.
  F6, F7 and F8 do not see this setting.
- **DDL cannot be cancelled:** Oracle commits `CREATE`, `ALTER`, `DROP` and
  `TRUNCATE` at once, along with any earlier uncommitted changes in the same
  run. Pressing *Cancel* when Sui asks you to confirm does **not** undo them.
- **PL/SQL blocks:** Sui splits the text at every `;`, which breaks
  `BEGIN … END;` blocks and `CREATE PROCEDURE`. Change **SQL delimiter** in the
  Sui options to a character that is not in your code, such as `~`, before
  running them, then change it back.
- **SQL\*Plus commands** such as `DESCRIBE`, `SET SERVEROUTPUT ON` and a `/` on
  its own line are not SQL and do not work in Sui.

## Useful driver properties

Add these on the **JDBC Properties** tab. They apply to all Oracle connections. To
set one for a single connection, use its URL in place of `jdbc:oracle`.

| Key | Value | Effect |
|---|---|---|
| `jdbc:oracle.defaultRowPrefetch` | `500` | Fetches more rows per network trip (default 10). Faster for large results |
| `jdbc:oracle.remarksReporting` | `true` | Lets Sui read table and column comments. Can make listings slower |
| `jdbc:oracle.includeSynonyms` | `true` | Includes synonyms when listing columns |

Other properties can be added the same way, including names that begin with
`oracle.net.`, `oracle.jdbc.` or `javax.net.ssl.`.

Sui gives up on a connection attempt after 90 seconds; see [ConnDB](ConnDB.md).

## Troubleshooting

| Message | What to check |
|---|---|
| `No suitable driver` or status *Not loaded* | Check the JAR on the **Driver / JAR** tab and click **Reload JARs** |
| `ORA-12505` (SID not known) | The name is probably a service name. Use the **Oracle-Service** driver |
| `ORA-12514` (service not known) | Check the spelling of the service name, and that the database is open. If the name is a SID, use the **Oracle-Thin** driver |
| `ORA-12154` or "could not resolve the connect identifier" | Check the spelling of the TNS alias, and that `oracle.net.tns_admin` points to the folder with `tnsnames.ora` |
| `unable to find valid certification path` or `PKIX path building failed` | The server certificate is not trusted. See step 2 in section 6 |
| Wallet or SSL error, such as *SSO KeyStore not available* | Check that the `oraclepki` JAR is loaded together with the driver, in the same version |
| `ORA-12541` or a timeout | Check the host and port, the firewall, and that the Oracle listener is running |
| `ORA-01017` (invalid user or password) | Passwords are case-sensitive. Repeated failures can lock the account |
| `ORA-28000` (account locked) | Ask the administrator to unlock it |
| `ORA-28040` (no matching authentication protocol) | The driver and the database versions are too far apart. Try an older driver for an old database |
| `ORA-00942` (table or view does not exist) | Add the schema to the name, such as `HR.EMPLOYEES`, and check that you have access |
