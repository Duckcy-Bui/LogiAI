const DB_NAME = 'logiai-local', STORE = 'localSessions', VERSION = 1;
const isStr = v => typeof v === 'string';
const isObj = v => v !== null && typeof v === 'object' && !Array.isArray(v);
let dbPromise = null;

export function newId() {
  const c = globalThis.crypto;
  if (c && typeof c.randomUUID === 'function') return c.randomUUID();
  const b = new Uint8Array(16);
  if (c && typeof c.getRandomValues === 'function') c.getRandomValues(b);
  else for (let i = 0; i < 16; i++) b[i] = Math.floor(Math.random() * 256);
  return 'local-' + Array.from(b, x => x.toString(16).padStart(2, '0')).join('');
}
function openDb() {
  if (dbPromise) return dbPromise;
  dbPromise = new Promise((resolve, reject) => {
    if (!globalThis.indexedDB) return reject(new Error('Trình duyệt không hỗ trợ hoặc đang chặn IndexedDB.'));
    let req;
    try { req = indexedDB.open(DB_NAME, VERSION); } catch (e) { return reject(e); }
    req.onupgradeneeded = () => { if (!req.result.objectStoreNames.contains(STORE)) req.result.createObjectStore(STORE, { keyPath: 'id' }); };
    req.onsuccess = () => { const db = req.result; db.onversionchange = () => { db.close(); dbPromise = null; }; resolve(db); };
    req.onerror = () => reject(req.error || new Error('Không mở được IndexedDB.'));
    req.onblocked = () => reject(new Error('IndexedDB đang bị một tab khác chặn.'));
  });
  dbPromise.catch(() => { dbPromise = null; });
  return dbPromise;
}
async function run(mode, work) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    let tx, out;
    try { tx = db.transaction(STORE, mode); work(tx.objectStore(STORE), v => { out = v; }); }
    catch (e) { try { if (tx) tx.abort(); } catch { /* already finished */ } return reject(e); }
    tx.oncomplete = () => resolve(out);
    tx.onerror = () => reject(tx.error || new Error('Lỗi giao dịch IndexedDB.'));
    tx.onabort = () => reject(tx.error || new Error('Giao dịch IndexedDB bị huỷ, có thể do hết dung lượng.'));
  });
}

const nonEmpty = v => isStr(v) && v !== '';
const isRow = v => Number.isInteger(v) && v > 0;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const HS8 = /^[0-9]{8}$/, HS422 = /^[0-9]{4}\.[0-9]{2}\.[0-9]{2}$/, SHA = /^[0-9a-f]{64}$/i;
const SHEET = 'BT2026', EFFECTIVE = 'source_declared_effective_date', UNKNOWN = 'unknown';
// Schema copy of backend/tax_fields.py TAX_COLUMNS (tax_01..tax_33 ordinal order) and LEGAL_DATE. Not a runtime dependency.
const TAX_COLUMNS = [
  ['K', 'NK\nTT'], ['N', 'NK\nưu\nđãi'], ['Q', 'VAT'], ['T', 'ACFTA'],
  ['W', 'ATIGA'], ['Z', 'AJCEP'], ['AC', 'VJEPA'], ['AF', 'AKFTA'],
  ['AI', 'AANZFTA'], ['AL', 'AIFTA'], ['AO', 'VKFTA'], ['AR', 'VCFTA'],
  ['AU', 'VN-EAEU'], ['AX', 'CPTPP'], ['BA', 'AHKFTA'], ['BD', 'VNCU'],
  ['BG', 'EVFTA'], ['BJ', 'UKVFTA'], ['BM', 'VN-LAO'], ['BP', 'VN-CAM'],
  ['BS', 'VIFTA'], ['BV', 'RCEPT-A'], ['BW', 'RCEPT-B'], ['BX', 'RCEPT-C'],
  ['BY', 'RCEPT-D'], ['BZ', 'RCEPT-E'], ['CA', 'RCEPT-F'], ['CG', 'TT\nĐB'],
  ['CJ', 'XK'], ['CM', 'XK\nCP\nTPP'], ['CP', 'XK\nEV'], ['CS', 'XK\nUKV'],
  ['CV', 'Thuế BV\nMT']
];
const TAX_KEYS = TAX_COLUMNS.map((_, i) => 'tax_' + String(i + 1).padStart(2, '0'));
// LEGAL_DATE: 1..3 -> own legal/date columns, source-declared effective; 22..27 -> shared CB/CC, kind unknown; all others unmapped (null).
const kindOf = n => (n <= 3 ? EFFECTIVE : UNKNOWN);
const mapped = n => n <= 3 || (n >= 22 && n <= 27);
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const validProv = p => isObj(p) && nonEmpty(p.file) && isStr(p.sha256) && SHA.test(p.sha256) && p.sheet === SHEET && isRow(p.row) && p.cell === 'F' + p.row;
const validPart = d => isObj(d) && isStr(d.raw) && d.sheet === SHEET && isRow(d.row) && d.cell === 'G' + d.row;
const validFlag = x => isObj(x) && nonEmpty(x.code) && Array.isArray(x.cells) && x.cells.every(nonEmpty);
const validTax = (t, n, mp) => {
  if (!isObj(t)) return false;
  const [col, label] = TAX_COLUMNS[n - 1], kind = kindOf(n), tp = t.provenance;
  return t.fieldId === TAX_KEYS[n - 1] && t.column === col && t.sourceLabelRaw === label && t.displayLabel === label.split(/\s+/).filter(Boolean).join(' ')
    && isStr(t.rawValue) && t.normalizedValue === null && t.rateType === 'unknown'
    && t.availability === (t.rawValue === '' ? 'BLANK_IN_SOURCE' : 'PRESENT')
    && (mapped(n) ? isStr(t.legalRaw) && isStr(t.sourceDateRaw) : t.legalRaw === null && t.sourceDateRaw === null)
    && t.dateKind === kind && t.effectiveDateRaw === (kind === EFFECTIVE ? t.sourceDateRaw : null)
    && isObj(tp) && tp.file === mp.file && tp.sha256 === mp.sha256 && tp.sheet === SHEET && tp.row === mp.row && tp.cell === col + mp.row
    && typeof tp.cellPresent === 'boolean' && (t.rawValue === '' || tp.cellPresent === true);
};
const validMatch = (m, hs) => {
  if (!isObj(m) || !validProv(m.provenance) || !Array.isArray(m.descriptionRawParts) || !m.descriptionRawParts.every(validPart)) return false;
  const p = m.provenance, parts = m.descriptionRawParts, last = parts[parts.length - 1];
  return m.hsRaw === hs && m.hsNormalized === hs && m.reviewStatus === 'VALIDATED_LEXICAL'
    && m.sourceRecordId === `${p.sha256}:${SHEET}:${p.row}`
    && last !== undefined && last.row === p.row
    && isStr(m.descriptionComposed) && m.descriptionComposed === parts.map(d => d.raw).join('\n')
    && isStr(m.unitRaw) && Array.isArray(m.sourceFlags) && m.sourceFlags.every(validFlag)
    && isObj(m.taxes) && Object.keys(m.taxes).length === 33 && TAX_KEYS.every((k, i) => own(m.taxes, k) && validTax(m.taxes[k], i + 1, p));
};
export const validResponse = r => {
  if (!isObj(r) || !isStr(r.inputRaw) || !(HS8.test(r.inputRaw) || HS422.test(r.inputRaw))) return false;
  const hs = r.inputRaw.replace(/\./g, '');
  return r.status === 'OK' && r.mode === 'code' && isStr(r.lookupId) && UUID.test(r.lookupId)
    && HS8.test(hs) && r.normalizedInput === hs && nonEmpty(r.sourceVersion)
    && Array.isArray(r.candidates) && r.candidates.length === 0 && Array.isArray(r.questions) && r.questions.length === 0
    && Array.isArray(r.issues) && r.issues.every(isObj)
    && Array.isArray(r.exactMatches) && r.exactMatches.length > 0 && r.exactMatches.every(m => validMatch(m, hs));
};
const validSession = s => isObj(s) && s.schemaVersion === 1 && isStr(s.id) && isStr(s.createdAt) && isStr(s.updatedAt) && Array.isArray(s.entries) && s.entries.length > 0 && s.entries.every(e => isObj(e) && isStr(e.lookupId) && isStr(e.savedAt) && validResponse(e.response) && e.lookupId === e.response.lookupId);

export async function listSessions() {
  const all = (await run('readonly', (st, set) => { const r = st.getAll(); r.onsuccess = () => set(r.result); })) || [];
  const sessions = all.filter(validSession).sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
  return { sessions, invalid: all.length - sessions.length };
}
export async function getSession(id) {
  const s = await run('readonly', (st, set) => { const r = st.get(id); r.onsuccess = () => set(r.result); });
  return validSession(s) ? s : null;
}
export function saveEntry(id, createdAt, response) {
  if (!isStr(id) || !validResponse(response)) return Promise.reject(new Error('Dữ liệu không hợp lệ nên không được lưu.'));
  const snap = JSON.parse(JSON.stringify(response)), now = new Date().toISOString();
  return run('readwrite', (st, set) => {
    const r = st.get(id);
    r.onsuccess = () => {
      const cur = validSession(r.result) ? r.result : { schemaVersion: 1, id, createdAt: isStr(createdAt) ? createdAt : now, updatedAt: now, entries: [] };
      if (!cur.entries.some(e => e.lookupId === snap.lookupId)) cur.entries.push({ lookupId: snap.lookupId, savedAt: now, response: snap });
      cur.updatedAt = now;
      st.put(cur);
      set(cur);
    };
  });
}
export const deleteSession = id => run('readwrite', st => { st.delete(id); });
export const clearAll = () => run('readwrite', st => { st.clear(); });
