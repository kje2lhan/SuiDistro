# Release Notes — Sui 0.76B

**Branch:** `0.76B`  
**Base:** `Sui 0.76A` (connect timeout, AS/400 support)  
**Date:** 2026-12-21  

---

## Summary of Changes

| Area | Type | Description |
|---|---|---|
| Oracle | New feature | **Connect with a service name.** New driver choice *Oracle-Service* in Connection Manager. Use it for pluggable databases and most current Oracle installations. *Oracle-Thin* still connects with a SID |
| Oracle | New feature | **TNS aliases and wallets.** New driver choice *Oracle-TNS* connects with a name from `tnsnames.ora`. The folder and the wallet are set in `SuiConnPref.pro` |
| Oracle | New feature | **Encrypted connections using the certificates in Windows.** Set `javax.net.ssl.trustStoreType` to `Windows-ROOT` and Sui passes the root certificates in the Windows certificate store to the Oracle driver |
| Oracle | New feature | **F6, F7 and F8 work on Oracle connections:** F6 = columns, F7 = table space and size, F8 = view definition. The SQL Object Tree right-click menu has the same choices |
| Oracle | Bug fix | **F3 finds tables when the schema is typed in lowercase**, for example `system.he` |
| Connections | Improvement | Property names that contain dots, such as `oracle.net.tns_admin`, can be used in `SuiConnPref.pro` |
| Connections | Changed | If several entries in `SuiConnPref.pro` set the same property for a connection, the one with the longest matching URL prefix is used. This applies to all databases |
| Docs | New | [Oracle.md](Oracle.md): using Sui with Oracle. Also in the toolbar *Help (i)* menu |
| Version | Bump | `0.76A` → `0.76B` (`Ver` string, About dialog, Excel export stamp, `pom.xml`) |

---

## Details

### Which Oracle driver choice to use

| Driver | Connects with | URL |
|---|---|---|
| **Oracle-Service** | Service name | `jdbc:oracle:thin:@//server:port/service` |
| **Oracle-Thin** | SID | `jdbc:oracle:thin:@server:port:sid` |
| **Oracle-TNS** | TNS alias | `jdbc:oracle:thin:@alias` |

The error `ORA-12505` often means that a service name was entered as a SID.
Change the driver to *Oracle-Service*, fill in the service name and save.

The Oracle driver is not included in Sui. Download it and add the JAR on the
*Driver / JAR* tab. See [Oracle.md](Oracle.md#2-download-the-driver).

### View definitions (F8)

F8 lists the view text in two columns:

- `TEXT` has the full definition, but is empty (`?`) for views that belong to
  another container, such as Oracle's own views seen from a pluggable database.
- `TEXT_VC` has the definition in both cases, but at most 4000 bytes of it.
  `TEXT_LENGTH` shows how long the full definition is.

F8 requires Oracle 12.2 or later.

### Tested with

Connecting with a service name and F6, F7 and F8 have been tested with Oracle AI
Database 26ai Free. TNS aliases, wallets and encrypted connections have not yet
been tested against an Oracle server.

### Known limitations

- F3 and F4 do not find Oracle tables that were created in quotes with
  lowercase letters, such as `"MyTable"`.
- Sui splits statements at `;`, so a PL/SQL block needs another delimiter. See
  [Oracle.md](Oracle.md#good-to-know).

---

## Files Changed

| File | Change |
|---|---|
| `src/OracleCatalog.java` | New: catalog queries for Oracle |
| `src/OracleTrustStore.java` | New: makes the Windows root certificates available to the Oracle driver |
| `src/ConnPrefs.java` | New: selects the driver properties in `SuiConnPref.pro` that apply to a URL |
| `src/ConnDB.java` | Uses `ConnPrefs` and `OracleTrustStore` |
| `src/ConnManager.java` | *Service name* and *TNS alias* field labels |
| `src/SQLTreePanel.java` | Oracle items in the table popup menu |
| `src/TableProvider.java` | F3 converts the schema to uppercase on Oracle |
| `src/Sui.java` | Oracle support for F6/F7/F8; version bump |
| `src/SuiTb.java` | Oracle page in the Help menu |
| `src/ExpXLS.java`, `src/ExpXLSRS.java` | Version stamp `0.76B` |
| `src/driver.pro`, `src/url.pro` | `Oracle-Service` and `Oracle-TNS` drivers and URL templates |
| `pom.xml` | Version `0.76B` |
| `docs/Oracle.md` | New |
| `docs/ConnManager.md`, `USAGE.md` | Oracle fields, property names that contain dots, F-keys |
| `README.md`, `docs/Changelog.md` | 0.76B links and entry |
