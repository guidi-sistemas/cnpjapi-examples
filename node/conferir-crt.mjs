// Confere o CRT da NF-e de um emitente pela API da CNPJAPI (https://cnpjapi.com.br).
// Le o campo CrtCompativeis: os CRTs que batem com o regime da empresa na base da Receita,
// que e o que a rejeicao 180 (NT 2026.007) confere. [4] MEI, [1, 2] Simples, [3] Regime Normal.
// Guia: https://cnpjapi.com.br/guias/rejeicao-180-crt-emitente
// Requer Node.js 18+ (fetch nativo). Modulo ES (.mjs).
// Uso: CNPJAPI_KEY=cnpj_sua_chave node conferir-crt.mjs 00776574000156 3
//      (o 2o argumento, opcional, e o CRT configurado no emissor)

const cnpj = process.argv[2] ?? "00776574000156";
const crtDoEmissor = process.argv[3] ? Number(process.argv[3]) : null;
const apiKey = process.env.CNPJAPI_KEY ?? "cnpj_sua_chave";

const regimes = { 4: "MEI", 1: "Simples Nacional", 3: "Regime Normal" };

const resposta = await fetch(`https://api.cnpjapi.com.br/${cnpj}`, {
  headers: { Authorization: `Bearer ${apiKey}` },
});

if (!resposta.ok) {
  console.error(`Falha na consulta: HTTP ${resposta.status}`);
  process.exit(1);
}

const { RazaoSocial, CrtCompativeis: crts } = await resposta.json();
console.log(RazaoSocial);

if (crts === null) {
  // Raro: o regime não foi informado na consulta. Não presuma o Regime Normal.
  console.log("Regime não informado: confirme com o contador antes de emitir");
  process.exit(0);
}

// Confira se o CRT está na lista, sem depender da posição: a lista pode crescer.
console.log(`Regime: ${regimes[Math.min(...crts)] ?? "?"} - CRTs compatíveis: [${crts.join(", ")}]`);
if (crts.includes(2)) {
  console.log("  O CRT 2 é para quem excedeu o sublimite de receita; a escolha entre 1 e 2 é do contador.");
}

if (crtDoEmissor !== null) {
  console.log(
    crts.includes(crtDoEmissor)
      ? `CRT ${crtDoEmissor} do emissor: compatível`
      : `CRT ${crtDoEmissor} do emissor: diferente do regime na Receita, risco de rejeição 180`,
  );
}
