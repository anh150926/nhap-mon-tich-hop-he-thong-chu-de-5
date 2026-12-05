// Native SVG architecture figures. Run with the Codex bundled Node runtime.
const fs = require('node:fs');
const path = require('node:path');
const sharp = require(path.join(path.dirname(process.execPath), '..', 'node_modules', 'sharp'));
const out = path.join(__dirname, 'images');
const esc = s => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;');

function node(x, y, width, lines, height = 200) {
  const first = y + (height - (lines.length - 1) * 43) / 2 + 12;
  return `<rect x="${x}" y="${y}" width="${width}" height="${height}" fill="white" stroke="black" stroke-width="2.5"/>` +
    lines.map((line, i) => `<text x="${x + width / 2}" y="${first + i * 43}" text-anchor="middle" font-size="38"${i === 0 ? ' font-weight="bold"' : ''}>${esc(line)}</text>`).join('');
}

function diagram(hub, count) {
  const height = hub ? 920 : 740;
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="${height}" viewBox="0 0 1400 ${height}"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="black"/></marker></defs><rect width="1400" height="${height}" fill="white"/><g font-family="Times New Roman" fill="black">`;
  svg += node(430, 30, 540, ['Academic 8001', 'POST /registrations', hub ? 'Gửi sự kiện chuẩn' : 'Mapping và gọi đích']);
  const sourceBottom = hub ? 510 : 230;
  const joinY = hub ? 575 : 320;
  const targetY = hub ? 640 : 400;
  if (hub) {
    svg += '<path d="M700 230 V300" fill="none" stroke="black" stroke-width="3" marker-end="url(#arrow)"/>';
    svg += node(430, 310, 540, ['Integration Hub 8000', 'POST /events/register', 'Mapping và định tuyến', 'Log tập trung']);
  }
  const centers = count === 3 ? [360, 1040] : [250, 700, 1150];
  const width = count === 3 ? 540 : 400;
  const destinations = [
    ['LMS 8002', 'POST /enrollments', 'ENROLLED', 'DB riêng'],
    ['Finance 8003', 'POST /invoices', 'CREATED', 'DB riêng'],
    ['Notification 8004', 'POST /notify', 'SIMULATED', 'DB riêng']
  ];
  svg += `<path d="M700 ${sourceBottom} V${joinY} M${centers[0]} ${joinY} H${centers.at(-1)}" fill="none" stroke="black" stroke-width="3"/>`;
  centers.forEach((cx, i) => {
    svg += `<path d="M${cx} ${joinY} V${targetY - 10}" fill="none" stroke="black" stroke-width="3" marker-end="url(#arrow)"/>`;
    svg += node(cx - width / 2, targetY, width, destinations[i]);
  });
  svg += `<text x="700" y="${height - 26}" text-anchor="middle" font-size="38">N = ${count} ứng dụng nghiệp vụ; ${hub ? count : count - 1} quan hệ nội bộ</text>`;
  return svg + '</g></svg>';
}

function sequence(key) {
  const labels = key === 'tc01' ? ['Client', 'Academic', 'LMS', 'Finance'] : ['Client', 'Academic', 'Hub', 'LMS', 'Finance', 'Notification'];
  const xs = Object.fromEntries(labels.map((label, i) => [label, 130 + i * 1340 / (labels.length - 1)]));
  const records = key === 'tc01' ? [
    ['Client', 'Academic', 'POST /registrations'],
    ['Academic', null, 'Lưu PENDING'],
    ['Academic', 'LMS', 'POST /enrollments'],
    ['LMS', 'Academic', '201 ENROLLED', 'return'],
    ['Academic', 'Finance', 'POST /invoices'],
    ['Finance', 'Academic', '201 CREATED', 'return'],
    ['Academic', 'Client', '201 SUCCESS', 'return']
  ] : key === 'tc05' ? [
    ['Client', 'Academic', 'POST /registrations'],
    ['Academic', null, 'Lưu PENDING'],
    ['Academic', 'Hub', 'Thử POST /events/register', 'failure'],
    ['Academic', null, 'CONNECTION_ERROR'],
    ['Academic', 'Client', '503 FAILED', 'return']
  ] : [
    ['Client', 'Academic', 'POST /registrations'],
    ['Academic', null, 'Lưu PENDING'],
    ['Academic', 'Hub', 'POST /events/register'],
    ['Hub', 'LMS', 'POST /enrollments'],
    ['LMS', 'Hub', '201 ENROLLED', 'return'],
    ['Hub', 'Finance', 'POST /invoices', 'failure'],
    ['Hub', null, 'TIMEOUT'],
    ['Hub', 'Notification', 'POST /notify'],
    ['Notification', 'Hub', '201 SIMULATED', 'return'],
    ['Hub', 'Academic', '200 PARTIAL', 'return'],
    ['Academic', 'Client', '200 PARTIAL', 'return']
  ];
  const height = 230 + records.length * 85 + 145;
  const notes = key === 'tc01' ? ['Hai đích xử lý thành công, các ID được giữ nguyên.'] : key === 'tc05' ? ['Hub dừng; các đích khác vẫn hoạt động.', 'Không ghi mới tại đích và không tự gửi bù.'] : ['LMS và Notification thành công; Finance thất bại.', 'Không tự rollback hoặc gửi bù sau khi Finance phục hồi.'];
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="${height}"><defs><marker id="seq-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="black"/></marker></defs><rect width="1600" height="${height}" fill="white"/><g font-family="Times New Roman" fill="black">`;
  for (const label of labels) {
    const x = xs[label];
    svg += `<rect x="${x - 110}" y="30" width="220" height="75" fill="white" stroke="black" stroke-width="2.5"/><text x="${x}" y="79" text-anchor="middle" font-size="38">${label}</text><line x1="${x}" y1="105" x2="${x}" y2="${height - 155}" stroke="#555" stroke-width="2" stroke-dasharray="13 12"/>`;
  }
  records.forEach(([sender, receiver, label, kind], i) => {
    const y = 190 + i * 85;
    if (receiver === null) {
      const width = Math.max(330, label.length * 30);
      const cx = Math.min(1600 - width / 2 - 20, xs[sender] + 160);
      svg += `<rect x="${cx - width / 2}" y="${y - 52}" width="${width}" height="64" fill="white" stroke="black" stroke-width="1.5"/><text x="${cx}" y="${y - 6}" font-size="44" text-anchor="middle">${esc(label)}</text>`;
      return;
    }
    const direction = xs[receiver] > xs[sender] ? 1 : -1;
    const x1 = xs[sender] + 14 * direction;
    const x2 = xs[receiver] - 14 * direction;
    const mid = (x1 + x2) / 2;
    const boxWidth = label.length * 22;
    svg += `<line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" stroke="black" stroke-width="3"${kind === 'return' ? ' stroke-dasharray="16 12"' : ''}${kind === 'failure' ? '' : ' marker-end="url(#seq-arrow)"'}/>`;
    if (kind === 'failure') svg += `<path d="M${x2 - 12} ${y - 12} l24 24 M${x2 - 12} ${y + 12} l24 -24" stroke="black" stroke-width="4"/>`;
    svg += `<rect x="${mid - boxWidth / 2 - 6}" y="${y - 61}" width="${boxWidth + 12}" height="48" fill="white"/><text x="${mid}" y="${y - 23}" text-anchor="middle" font-size="44">${esc(label)}</text>`;
  });
  notes.forEach((note, i) => { svg += `<text x="800" y="${height - 90 + i * 50}" text-anchor="middle" font-size="38">${esc(note)}</text>`; });
  return svg + '</g></svg>';
}

(async () => {
  fs.mkdirSync(out, { recursive: true });
  for (const hub of [false, true]) {
    for (const count of [3, 4]) {
      const name = `group_${hub ? 'hub' : 'p2p'}_${count}app`;
      const svg = diagram(hub, count);
      fs.writeFileSync(path.join(out, name + '.svg'), svg);
      await sharp(Buffer.from(svg), { density: 192 }).png().toFile(path.join(out, name + '.png'));
      process.stdout.write(name + '\n');
    }
  }
  for (const key of ['tc01', 'tc05', 'tc07']) {
    const name = 'group_sequence_' + key;
    const svg = sequence(key);
    fs.writeFileSync(path.join(out, name + '.svg'), svg);
    await sharp(Buffer.from(svg), { density: 192 }).png().toFile(path.join(out, name + '.png'));
    process.stdout.write(name + '\n');
  }
})().catch(e => { process.stderr.write(String(e)); process.exit(1); });
