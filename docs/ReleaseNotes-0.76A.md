# Release Notes — Sui 0.76A

**Branch:** `Sui076A`  
**Base:** `Sui 0.75Z` (mainframe integration, BigQuery-Google driver, build profiles)  
**Date:** 2026-12-19  

---

## Summary of Changes

| Area | Type | Description |
|---|---|---|
| Connections | Bug fix | **Connecting no longer hangs Sui.** Before, if a connect stalled (for example a BigQuery web login that was never completed or failed in the browser), the whole Sui window froze. Every connect now has a time limit, **90 seconds** by default. After that the attempt is abandoned with the message *No response within 90 seconds, connection attempt abandoned* |
| Connections | New feature | **Connecting dialog with Cancel.** If a connect started from the main window takes longer than 0.7 seconds, a *Connecting* dialog shows a countdown and a **Cancel** button. The windows keep repainting while it is open. Queries and the SQL Object Tree connect in the background and get the same limit, without the dialog |
| Connections | New setting | `SUI.CONNTIMEOUT` in `SuiSys.pro` sets the limit in seconds. `0` = no limit |
| Connections | Bug fix | A cached BigQuery connection whose validity check stops responding is replaced after 15 seconds instead of blocking. Expired BigQuery connections are closed in the background, so a dead network cannot block new connections |
| Drivers | New feature | **AS/400 (IBM i) connections.** Pick *AS/400* in the Driver dropdown in Connection Manager. The URL template is `jdbc:as400://&server/&dbname`. The JTOpen driver (`com.ibm.as400.access.AS400JDBCDriver`) is not bundled; add its JAR on the *Driver / JAR* tab |
| Query editor | New feature | **F6, F7 and F8 work on AS/400 connections**, using the `QSYS2` catalog: F6 = columns, F7 = table statistics (IBM i has no table spaces), F8 = view definition. The SQL Object Tree right-click menu has the same choices. See [AS400.md](AS400.md#good-to-know) |
| Docs | New | [MySQL.md](MySQL.md): setting up MySQL in Sui. [AS400.md](AS400.md): connecting to AS/400 (IBM i). Both are in the toolbar *Help (i)* menu |
| Version | Bump | `0.75Z` → `0.76A` (`Ver` string, About dialog, Excel export stamp, `pom.xml`) |

---

## Details

### Connect timeout (`ConnDB`, `ConnectTimeout`)

`ConnDB.getConn()` now opens the connection on a separate daemon thread and
waits for it for up to `SUI.CONNTIMEOUT` seconds:

```
SUI.CONNTIMEOUT=90
```

- The limit covers the whole web login, including the time spent typing a
  password or approving MFA in the browser. Raise it if your logins take
  longer.
- If the login completes after Sui has given up, that connection is closed and
  not cached. Connect again to use it.
- The limit applies to connecting only. A query that runs for a long time is
  not stopped. Use the cancel query button for that.
- Connections made by the *SQL Compare* window (`SQLSeqComp`, Db2 only) do not
  go through `ConnDB` and have no limit.

See [ConnDB.md](https://github.com/kje2lhan/SuiDistro/blob/main/docs/ConnDB.md#connect-timeout-suiconntimeout).

---

## Files Changed

| File | Change |
|---|---|
| `src/ConnectTimeout.java` | New: runs a blocking JDBC call with a time limit; *Connecting* dialog with countdown and Cancel when called on the Swing event thread |
| `src/ConnDB.java` | Connect and cached-connection validity check run through `ConnectTimeout`; `SUI.CONNTIMEOUT`; late connections and expired BigQuery connections closed in the background |
| `src/Db2iCatalog.java` | New: `QSYS2` catalog queries for AS/400 |
| `src/SQLTreePanel.java` | AS/400 items in the table popup menu |
| `src/Sui.java` | AS/400 support for F6/F7/F8; version bump |
| `src/ExpXLS.java`, `src/ExpXLSRS.java` | Version stamp `0.76A` |
| `src/driver.pro`, `src/url.pro` | `AS/400` driver and URL template |
| `pom.xml` | Version `0.76A`; comment about adding the JTOpen driver JAR |
| `docs/ConnDB.md` | *Connect timeout* section |
| `docs/MySQL.md`, `docs/AS400.md` | New |
| `src/SuiTb.java` | MySQL and AS/400 pages in the Help menu |
| `README.md`, `docs/Changelog.md` | 0.76A links and entry |
