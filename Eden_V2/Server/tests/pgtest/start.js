// Starts PGlite (a real PostgreSQL that runs inside Node.js) as a server, for the integration tests of the server.
//   node start.js [port]      default port 54329, an empty database in memory
// Then:  set EDEN_TEST_DB=Host=127.0.0.1;Port=54329;Username=postgres;Password=postgres;Database=postgres;Pooling=false;SSL Mode=Disable
// PGlite is a single-connection database; the server of pglite-socket queues the queries of up to 10 connections (maxConnections).
(async () => {
  const { PGlite } = await import('@electric-sql/pglite');
  const { PGLiteSocketServer } = await import('@electric-sql/pglite-socket');
  const port = Number(process.argv[2] || 54329);
  const db = await PGlite.create();
  const server = new PGLiteSocketServer({ db, port, host: '127.0.0.1', maxConnections: 10 });
  await server.start();
  console.log(`PGlite is ready on 127.0.0.1:${port}`);
  process.on('SIGINT', async () => { await server.stop(); await db.close(); process.exit(0); });
})().catch((e) => { console.error(e); process.exit(1); });

