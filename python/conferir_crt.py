"""Confere o CRT da NF-e de um emitente pela API da CNPJAPI (https://cnpjapi.com.br).

Lê o campo CrtCompativeis: os CRTs que batem com o regime da empresa na base da Receita,
que é o que a rejeição 180 (NT 2026.007) confere. [4] MEI, [1, 2] Simples Nacional,
[3] Regime Normal. Guia: https://cnpjapi.com.br/guias/rejeicao-180-crt-emitente

Requer: pip install requests
Uso:    CNPJAPI_KEY=cnpj_sua_chave python conferir_crt.py 00776574000156 3
        (o 2º argumento, opcional, é o CRT configurado no emissor)
"""

import os
import sys

import requests

REGIMES = {4: "MEI", 1: "Simples Nacional", 3: "Regime Normal"}


def crts_compativeis(cnpj: str, api_key: str) -> tuple[str, list[int] | None]:
    resposta = requests.get(
        f"https://api.cnpjapi.com.br/{cnpj}",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=10,
    )
    resposta.raise_for_status()
    empresa = resposta.json()
    return empresa["RazaoSocial"], empresa["CrtCompativeis"]


def main() -> None:
    cnpj = sys.argv[1] if len(sys.argv) > 1 else "00776574000156"
    crt_do_emissor = int(sys.argv[2]) if len(sys.argv) > 2 else None
    api_key = os.environ.get("CNPJAPI_KEY", "cnpj_sua_chave")

    razao, crts = crts_compativeis(cnpj, api_key)
    print(razao)

    if crts is None:
        # Raro: o regime não foi informado na consulta. Não presuma o Regime Normal.
        print("Regime não informado: confirme com o contador antes de emitir")
        return

    # Confira se o CRT está na lista, sem depender da posição: a lista pode crescer.
    print(f"Regime: {REGIMES.get(min(crts), '?')} - CRTs compatíveis: {crts}")
    if 2 in crts:
        print("  O CRT 2 é para quem excedeu o sublimite de receita; a escolha entre 1 e 2 é do contador.")

    if crt_do_emissor is not None:
        if crt_do_emissor in crts:
            print(f"CRT {crt_do_emissor} do emissor: compatível")
        else:
            print(f"CRT {crt_do_emissor} do emissor: diferente do regime na Receita, risco de rejeição 180")


if __name__ == "__main__":
    main()
