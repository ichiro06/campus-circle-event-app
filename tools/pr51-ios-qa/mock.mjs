import http from 'node:http';
const requests = [];
const id = '00000000-0000-4000-8000-000000000051';
const server = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://127.0.0.1:8799');
  res.setHeader('content-type', 'application/json');
  if (u.pathname === '/__qa/status') { res.end(JSON.stringify({ requests })); return; }
  requests.push({ method: req.method, path: u.pathname });
  console.log(JSON.stringify({ method: req.method, path: u.pathname }));
  if (req.method === 'GET' && ['/api/v1/circles', '/api/v1/tags'].includes(u.pathname)) {
    res.end(JSON.stringify({data: [], page: {hasMore:false, nextCursor:null, limit:20, totalCount:0}, meta:{requestId:id}}));
  } else { res.statusCode=404; res.end(JSON.stringify({status:404, code:'NOT_FOUND', requestId:id})); }
});
server.listen(8799, '127.0.0.1');
