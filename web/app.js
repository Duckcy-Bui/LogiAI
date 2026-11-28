import * as H from './history.js';

const $ = id => document.getElementById(id);
const S = { session: null, gen: 0, ctrl: null, resp: null, match: 0, histTok: 0, clearing: null };
const isObj = v => v !== null && typeof v === 'object' && !Array.isArray(v);
const txt = v => (v === null || v === undefined ? '' : String(v));
const MSG = {
  EMPTY_INPUT: 'Vui lòng nhập mã HS.',
  UNSUPPORTED_INPUT: 'Mã chưa đúng định dạng. Cần đúng 8 chữ số hoặc dạng 4.2.2 (ví dụ 5514.23.00).',
  UNSUPPORTED_MODE: 'Chế độ tra cứu này chưa được hỗ trợ.',
  NOT_FOUND: 'Không tìm thấy mã này trong snapshot nguồn hiện có.',
  SOURCE_UNAVAILABLE: 'Nguồn dữ liệu tạm thời không khả dụng. Vui lòng thử lại sau.',
  ERROR: 'Đã xảy ra lỗi không mong muốn. Vui lòng thử lại.'
};
function el(tag, props = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') n.className = v;
    else if (k === 'on') for (const [ev, f] of Object.entries(v)) n.addEventListener(ev, f);
    else n.setAttribute(k, v === true ? '' : String(v));
  }
  for (const c of kids.flat(Infinity)) if (c !== null && c !== undefined && c !== false) n.append(c instanceof Node ? c : String(c));
  return n;
}
const blank = () => el('span', { class: 'blank' }, 'Chưa có dữ liệu');
const orBlank = v => (txt(v) === '' ? blank() : txt(v));
const errText = e => (e && e.name === 'QuotaExceededError' ? 'bộ nhớ trình duyệt đã đầy' : txt(e && e.message) || 'lỗi lưu trữ trình duyệt');
const setStatus = t => { $('status').textContent = t; };
const showError = t => { $('error').textContent = t || ''; $('error').hidden = !t; };
const setSaved = (t, bad) => { $('saved').textContent = t; $('saved').classList.toggle('bad', !!bad); };
const histMsg = t => { $('histMsg').textContent = t; };
const setMenu = open => { $('sidebar').classList.toggle('open', open); $('menuBtn').setAttribute('aria-expanded', String(open)); };
const idle = () => { S.ctrl = null; $('form').removeAttribute('aria-busy'); };
const cancel = () => { S.gen++; if (S.ctrl) S.ctrl.abort(); idle(); };
const freshSession = () => ({ id: H.newId(), createdAt: new Date().toISOString(), entries: [] });
function showView(resp) {
  S.resp = resp; S.match = 0;
  $('empty').hidden = !!resp; $('result').hidden = !resp;
  if (resp) renderResult(); else $('result').replaceChildren();
}
function newSession() {
  cancel(); S.session = freshSession();
  showError(''); setStatus(''); setSaved(''); showView(null);
  $('code').value = ''; $('code').focus(); renderHistory();
}
async function lookup(raw) {
  cancel();
  const g = S.gen, sess = S.session;
  S.ctrl = new AbortController();
  showError(''); setSaved(''); setStatus('Đang tra cứu…'); $('form').setAttribute('aria-busy', 'true');
  let res, body = null;
  try {
    res = await fetch('/v0.1/lookups', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ mode: 'code', inputRaw: raw }), signal: S.ctrl.signal });
    const text = await res.text();
    try { body = JSON.parse(text); } catch { body = null; }
  } catch {
    if (g === S.gen) { idle(); setStatus(''); showError('Không kết nối được máy chủ. Vui lòng kiểm tra kết nối rồi thử lại.'); }
    return;
  }
  if (g !== S.gen) return;
  idle();
  if (res.ok && H.validResponse(body)) {
    if (!sess.entries.some(e => e.lookupId === body.lookupId)) sess.entries.push({ lookupId: body.lookupId, savedAt: new Date().toISOString(), response: body });
    setStatus(`Tìm thấy ${body.exactMatches.length} dòng nguồn khớp chính xác.`);
    showView(body);
    return persist(sess, body, g);
  }
  const iss = body && Array.isArray(body.issues) && isObj(body.issues[0]) ? body.issues[0] : {};
  const code = typeof iss.code === 'string' ? iss.code : '';
  setStatus(''); showView(null);
  showError((MSG[code] || txt(iss.message) || `Máy chủ trả về phản hồi không hợp lệ (HTTP ${res.status}).`) + (code ? ` [${code}]` : ''));
}
async function persist(sess, body, g) {
  try {
    if (S.clearing && g === S.gen) setSaved('Đang chờ xoá lịch sử xong rồi mới lưu…');
    while (S.clearing) await S.clearing;
    await H.saveEntry(sess.id, sess.createdAt, body);
    if (g === S.gen) setSaved('Đã lưu trên trình duyệt này');
  } catch (e) {
    const m = 'Chưa lưu được vào lịch sử: ' + errText(e);
    if (g === S.gen) setSaved(m, true); else histMsg(m);
  }
  renderHistory();
}
async function openSession(id) {
  if (S.clearing) { histMsg('Đang xoá lịch sử. Vui lòng chờ xong rồi mở phiên.'); return; }
  cancel(); setMenu(false);
  const g = S.gen;
  showError(''); setSaved(''); setStatus('Đang mở phiên đã lưu…');
  try {
    const s = await H.getSession(id);
    if (g !== S.gen) return;
    if (!s) { setStatus(''); showError('Không mở được phiên: phiên không tồn tại hoặc dữ liệu không hợp lệ.'); }
    else {
      S.session = s; setSaved('Đã lưu trên trình duyệt này');
      setStatus('Đang xem kết quả đã lưu, không tra lại. Bấm “Tra cứu” để tạo lượt tra mới.');
      const last = s.entries[s.entries.length - 1].response;
      $('code').value = last.inputRaw; showView(last);
    }
  } catch (e) {
    if (g === S.gen) { setStatus(''); showError('Không đọc được phiên: ' + errText(e)); }
  }
  renderHistory();
}
async function removeSession(id) {
  if (S.clearing) { histMsg('Đang xoá lịch sử. Vui lòng chờ xong.'); return; }
  let ph = null, g = -1;
  if (S.session && S.session.id === id) { newSession(); ph = S.session; g = S.gen; }
  try {
    await H.deleteSession(id);
    histMsg('Đã xoá phiên khỏi trình duyệt này.');
  } catch (e) {
    histMsg('Không xoá được phiên: ' + errText(e));
    const codeEl = $('code');
    if (ph && S.gen === g && S.session === ph && !ph.entries.length && !S.ctrl && codeEl && codeEl.value === '') return openSession(id);
  }
  renderHistory();
}
async function clearHistory() {
  if (S.clearing) return;
  if (!window.confirm('Xoá toàn bộ lịch sử tra cứu trên trình duyệt này? Thao tác này không thể hoàn tác.')) return;
  let done;
  S.clearing = new Promise(r => { done = r; });
  $('clearAll').disabled = true;
  newSession();
  histMsg('Đang xoá toàn bộ lịch sử…');
  try { await H.clearAll(); histMsg('Đã xoá toàn bộ lịch sử.'); }
  catch (e) { histMsg('Không xoá được lịch sử: ' + errText(e) + '. Các phiên đã lưu vẫn còn nguyên.'); }
  finally { S.clearing = null; $('clearAll').disabled = false; done(); renderHistory(); }
}
async function renderHistory() {
  const tok = ++S.histTok, list = $('histList');
  if (S.clearing) { list.replaceChildren(el('li', { class: 'fine' }, 'Đang xoá lịch sử…')); return; }
  let res;
  try { res = await H.listSessions(); } catch (e) {
    if (tok === S.histTok) { list.replaceChildren(el('li', { class: 'fine' }, 'Lịch sử không khả dụng.')); histMsg('Không đọc được lịch sử: ' + errText(e)); }
    return;
  }
  if (tok !== S.histTok) return;
  const items = res.sessions.map(s => {
    const title = txt(s.entries[0].response.inputRaw), cur = s.id === S.session.id;
    return el('li', { class: cur ? 'hist-item current' : 'hist-item' },
      el('button', { type: 'button', class: 'hist-open', 'aria-current': cur ? 'true' : null, on: { click: () => openSession(s.id) } },
        el('span', {}, title), el('small', {}, `${s.entries.length} lượt · ${new Date(s.updatedAt).toLocaleString('vi-VN')}`)),
      el('button', { type: 'button', class: 'hist-del', 'aria-label': `Xoá phiên ${title}`, title: 'Xoá phiên', on: { click: () => removeSession(s.id) } }, '×'));
  });
  if (!res.sessions.some(s => s.id === S.session.id)) items.unshift(el('li', { class: 'hist-item current' }, el('span', { class: 'hist-open' }, 'Phiên hiện tại · chưa lưu')));
  if (!res.sessions.length) items.push(el('li', { class: 'fine' }, 'Chưa có phiên nào được lưu.'));
  list.replaceChildren(...items);
  if (res.invalid) histMsg(`Đã bỏ qua ${res.invalid} phiên có dữ liệu không hợp lệ. Các phiên này không bị tự động xoá.`);
}
function renderResult() {
  const r = S.resp, ms = r.exactMatches, m = ms[S.match] || ms[0], p = isObj(m.provenance) ? m.provenance : {};
  const entries = S.session ? S.session.entries : [], kids = [];
  if (entries.length > 1) kids.push(el('div', { class: 'group', role: 'group', 'aria-label': 'Các lượt tra trong phiên' }, el('span', { class: 'fine' }, 'Lượt tra trong phiên:'),
    entries.map((e, i) => el('button', { type: 'button', class: 'chip', 'aria-pressed': String(e.response === r), on: { click: () => { $('code').value = txt(e.response.inputRaw); showView(e.response); } } }, `${i + 1}. ${txt(e.response.inputRaw)}`))));
  kids.push(el('div', { class: 'card' }, el('div', { class: 'eyebrow' }, 'Mã HS khớp chính xác'), el('h2', { class: 'hs' }, txt(m.hsRaw)),
    el('div', { class: 'badges' }, el('span', { class: 'badge cell' }, `Ô nguồn ${txt(p.sheet)}!${txt(p.cell)} · dòng ${txt(p.row)}`),
      el('span', { class: 'badge' }, `Snapshot ${txt(r.sourceVersion)}`), el('span', { class: 'badge ok' }, 'Khớp mã chính xác')),
    el('p', { class: 'fine' }, `Đã nhập “${r.inputRaw}” · chuẩn hoá ${r.normalizedInput}`)));
  if (ms.length > 1) kids.push(el('div', { class: 'group', role: 'group', 'aria-label': 'Các dòng nguồn trùng mã' },
    el('span', { class: 'fine' }, `Có ${ms.length} dòng nguồn trùng mã. Mỗi dòng được hiển thị riêng, không gộp:`),
    ms.map((x, i) => el('button', { type: 'button', class: 'chip', 'aria-pressed': String(i === S.match), on: { click: () => { S.match = i; renderResult(); } } }, `Dòng ${isObj(x.provenance) ? txt(x.provenance.row) : i + 1}`))));
  kids.push(el('div', { class: 'card' }, el('h3', {}, 'Mô tả và đơn vị (nguyên văn nguồn)'), flagNote(m), el('dl', { class: 'kv' },
    el('dt', {}, 'Mô tả ghép'), el('dd', {}, orBlank(m.descriptionComposed)),
    el('dt', {}, 'Phần mô tả gốc'), el('dd', {}, el('ul', { class: 'parts' }, m.descriptionRawParts.map(d => el('li', {}, el('span', { class: 'badge cell' }, `${txt(d.sheet)}!${txt(d.cell)}`), ' ', orBlank(d.raw))))),
    el('dt', {}, 'Đơn vị tính'), el('dd', {}, orBlank(m.unitRaw)),
    el('dt', {}, 'Dòng nguồn'), el('dd', {}, `${txt(p.file)} · sheet ${txt(p.sheet)} · dòng ${txt(p.row)}`),
    el('dt', {}, 'SHA-256'), el('dd', {}, el('code', {}, txt(p.sha256))))));
  const taxes = Object.values(m.taxes).sort((a, b) => a.fieldId.localeCompare(b.fieldId, 'en', { numeric: true }));
  const tbody = el('tbody'), count = el('span', { class: 'fine', 'aria-live': 'polite' });
  const fill = q => {
    const k = q.trim().toLowerCase();
    const rows = taxes.map((t, i) => [t, i]).filter(([t]) => !k || `${t.fieldId} ${txt(t.displayLabel)} ${txt(t.sourceLabelRaw)}`.toLowerCase().includes(k));
    tbody.replaceChildren(...rows.map(([t, i]) => taxRow(t, i)));
    count.textContent = `Hiển thị ${rows.length}/${taxes.length} trường`;
  };
  kids.push(el('div', { class: 'card' },
    el('div', { class: 'tax-head' }, el('h3', {}, `Thuế và phí · ${taxes.length} trường`), el('label', { class: 'sr', for: 'taxFilter' }, 'Lọc trường thuế'),
      el('input', { id: 'taxFilter', type: 'search', placeholder: 'Lọc theo tên trường…', on: { input: e => fill(e.target.value) } }), count),
    taxes.length === 33 ? null : el('p', { class: 'warn' }, `Nguồn trả về ${taxes.length} trường, khác với 33 trường dự kiến.`),
    el('p', { class: 'fine' }, 'Giá trị được hiển thị nguyên văn từ ô nguồn. Hệ thống không tự thêm %, không quy đổi và không tự chọn mức VAT. Ô trống hiển thị “Chưa có dữ liệu”, khác với giá trị 0. Snapshot nguồn không phải xác nhận pháp lý hiện hành.'),
    el('div', { class: 'scroll' }, el('table', {}, el('thead', {}, el('tr', {}, ['STT', 'Trường thuế', 'Giá trị gốc', 'Căn cứ pháp lý', 'Chi tiết'].map(h => el('th', { scope: 'col' }, h)))), tbody))));
  $('result').replaceChildren(...kids);
  fill('');
}
function flagNote(m) {
  const f = Array.isArray(m.sourceFlags) ? m.sourceFlags : [];
  if (!f.length) return null;
  const sheet = isObj(m.provenance) ? txt(m.provenance.sheet) : '';
  const refs = new Set(m.descriptionRawParts.map(d => `${txt(d.sheet)}!${txt(d.cell)}`));
  for (const x of f) if (isObj(x) && Array.isArray(x.cells)) for (const c of x.cells) if (txt(c) !== '') refs.add(sheet ? `${sheet}!${txt(c)}` : txt(c));
  return el('p', { class: 'warn', role: 'note' }, `Dòng này có cảnh báo cấu trúc từ nguồn: phần mô tả hoặc mã có thể thiếu ngữ cảnh. Vui lòng đối chiếu trực tiếp các ô nguồn: ${[...refs].join(', ')}. Hệ thống không tự bổ sung hay suy đoán phần mô tả.`);
}
function valueNode(t) {
  if (t.availability === 'BLANK_IN_SOURCE' || t.rawValue === '') return blank();
  if (t.rawValue.trim() === '') return el('span', { class: 'fine' }, 'Ô nguồn có giá trị nhưng chỉ gồm khoảng trắng');
  if (t.rawValue.trim() === '0') return el('span', { class: 'zero' }, el('code', {}, t.rawValue), 'giá trị 0 có trong nguồn');
  return el('code', {}, t.rawValue);
}
function taxRow(t, i) {
  const p = isObj(t.provenance) ? t.provenance : {}, known = t.dateKind === 'source_declared_effective_date', label = txt(t.sourceLabelRaw);
  const d = (k, v) => [el('dt', {}, k), el('dd', {}, orBlank(v))];
  return el('tr', {}, el('td', {}, String(i + 1)),
    el('td', {}, el('div', {}, orBlank(t.displayLabel)), label && label !== txt(t.displayLabel) ? el('small', { class: 'fine' }, `Nhãn gốc: ${label}`) : null),
    el('td', {}, valueNode(t)), el('td', {}, orBlank(t.legalRaw)),
    el('td', {}, el('details', {}, el('summary', {}, 'Nguồn'), el('dl', { class: 'kv small' },
      d('Mã trường', t.fieldId), d('Cột', t.column), d('Nhãn gốc', label), d('Căn cứ nguyên văn', t.legalRaw), d('Ngày ghi trong nguồn', t.sourceDateRaw),
      d('Loại ngày', known ? 'Ngày hiệu lực do nguồn khai báo' : 'Chưa xác định. Đây là giới hạn của nguồn, không được coi là ngày hiệu lực hiện hành.'),
      known ? d('Ngày hiệu lực theo nguồn', t.effectiveDateRaw) : null,
      d('Ô nguồn', `${txt(p.sheet)}!${txt(p.cell)} · dòng ${txt(p.row)}`), d('Tệp', p.file), d('SHA-256', p.sha256)))));
}
async function loadSource() {
  const badge = $('snapBadge'), box = $('sourceBody');
  try {
    const res = await fetch('/v0.1/source', { headers: { Accept: 'application/json' } });
    const s = await res.json();
    if (!res.ok || !isObj(s)) throw new Error('source');
    const counts = isObj(s.counts) ? Object.entries(s.counts) : [], lims = Array.isArray(s.limitations) ? s.limitations : [];
    const show = v => (typeof v === 'object' && v !== null ? JSON.stringify(v) : txt(v));
    badge.textContent = `Snapshot ${txt(s.snapshot)}`;
    box.replaceChildren(el('div', {}, el('p', { class: 'warn' }, `Snapshot ${txt(s.snapshot)} của tệp nguồn. Đây không phải xác nhận pháp lý hiện hành.`),
      el('dl', { class: 'kv' }, el('dt', {}, 'Tệp'), el('dd', {}, txt(s.file)), el('dt', {}, 'Sheet'), el('dd', {}, txt(s.sheet)),
        el('dt', {}, 'SHA-256'), el('dd', {}, el('code', {}, txt(s.sha256))), counts.map(([k, v]) => [el('dt', {}, `Số lượng · ${k}`), el('dd', {}, show(v))])),
      lims.length ? [el('h3', {}, 'Giới hạn của nguồn'), el('ul', {}, lims.map(l => el('li', {}, show(l))))] : null));
  } catch {
    badge.textContent = 'Nguồn: chưa tải được';
    box.replaceChildren(el('p', { class: 'warn' }, 'Không tải được thông tin nguồn. Nếu nguồn không khả dụng, kết quả tra cứu sẽ báo lỗi rõ ràng.'));
  }
}
S.session = freshSession();
$('form').addEventListener('submit', e => { e.preventDefault(); lookup($('code').value); });
document.querySelectorAll('[data-example]').forEach(b => b.addEventListener('click', () => { $('code').value = b.dataset.example; lookup(b.dataset.example); }));
$('newSession').addEventListener('click', () => { newSession(); setMenu(false); });
$('clearAll').addEventListener('click', clearHistory);
$('menuBtn').addEventListener('click', () => { const open = !$('sidebar').classList.contains('open'); setMenu(open); if (open) $('newSession').focus(); });
$('closeMenu').addEventListener('click', () => { setMenu(false); $('menuBtn').focus(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('sidebar').classList.contains('open')) { setMenu(false); $('menuBtn').focus(); } });
loadSource();
renderHistory();
