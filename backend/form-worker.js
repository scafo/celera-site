// Cloudflare Worker: riceve il modulo "Prenota la demo" di celera.ch e invia le email tramite Resend.
// Variabili da impostare nel Worker (Settings > Variables, come "Secret" per la chiave):
//   RESEND_API_KEY  chiave API di Resend
//   TEAM_EMAIL      dove arrivano le richieste (es. info@celera.ch)
//   FROM_EMAIL      mittente verificato su Resend (es. Celera <info@celera.ch>)
// Poi incolla l'indirizzo del Worker in ENDPOINT dentro index.html.

const ORIGIN = 'https://celera.ch';
const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const cors = { 'Access-Control-Allow-Origin': ORIGIN, 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' };

async function send(env, payload) {
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: env.FROM_EMAIL, ...payload }),
  });
  if (!r.ok) throw new Error('resend ' + r.status);
}

export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    if (req.method !== 'POST') return new Response('Method not allowed', { status: 405, headers: cors });
    let d;
    try { d = await req.json(); } catch { return new Response('Bad request', { status: 400, headers: cors }); }
    const ok = d.consenso === true && d.nome && d.azienda && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email || '');
    if (!ok || String(d.nome).length > 120 || String(d.azienda).length > 160) return new Response('Bad request', { status: 400, headers: cors });
    try {
      await send(env, {
        to: [env.TEAM_EMAIL],
        reply_to: d.email,
        subject: `Nuova richiesta demo: ${d.azienda}`,
        html: `<p><b>${esc(d.nome)}</b> (${esc(d.azienda)})</p><p>Email: ${esc(d.email)}<br>Telefono: ${esc(d.telefono) || '-'}<br>Interesse: ${esc(d.interesse)}</p><p>Consenso privacy: sì<br>Pagina: ${esc(d.pagina)}</p>`,
      });
      // Conferma a chi ha compilato il modulo: testo da rivedere.
      await send(env, {
        to: [d.email],
        subject: 'Abbiamo ricevuto la tua richiesta | Celera',
        html: `<p>Ciao ${esc(String(d.nome).split(' ')[0])},</p><p>grazie per l’interesse in Celera. Ti richiamiamo entro un giorno lavorativo per fissare la demo.</p><p>Il team Celera</p>`,
      });
    } catch (e) {
      return new Response('Server error', { status: 502, headers: cors });
    }
    return new Response('ok', { headers: cors });
  },
};
