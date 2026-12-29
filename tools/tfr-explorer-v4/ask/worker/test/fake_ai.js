// A stand-in for OpenRouter on this computer. It answers from the DATA it is sent, so tests cost nothing.
import http from 'node:http';
http.createServer((q, s) => { let t = ''; q.on('data', d => t += d).on('end', () => {
  const b = JSON.parse(t), u = b.messages[1].content, d = JSON.parse(u.slice(5, u.lastIndexOf('\n\nQUESTION\n'))), Q = u.slice(u.lastIndexOf('\n\nQUESTION\n') + 11), c = Object.keys(d.countries).pop(), C = d.countries[c];
  let status = 200, a = { answer: [`FAKE. ${C.name} had ${C.history[2023].births} births in 2023.`, '<b>not bold</b>'], limit: 'Fake limit.', show: 'births', country: c };
  if (/budget/.test(Q)) status = 403; if (/wrong/.test(Q)) a.answer = ['It fell 37.4%.']; if (/phones/.test(Q)) a.show = 'phones'; if (/trick/.test(Q)) { a.show = 'recover'; a.country = 'ZZZ'; }
  setTimeout(() => { s.writeHead(status, { 'Content-Type': 'application/json' }); s.end(JSON.stringify({ choices: [{ finish_reason: 'stop', message: { content: JSON.stringify(a) } }] })); }, /slow/.test(Q) ? 3000 : 100); }); }).listen(8799, '127.0.0.1');
