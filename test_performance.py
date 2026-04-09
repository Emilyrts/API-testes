import pytest
import asyncio
import time
from httpx import AsyncClient
from httpx import ASGITransport

from api_pagamentos import app

@pytest.mark.asyncio
@pytest.mark.parametrize("qtd_requisicoes", [5, 20, 50])
async def test_performance_pagamentos(qtd_requisicoes):
    
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        
        async def fazer_requisicao():
            response = await client.get("/processar")
            return response

        inicio = time.perf_counter()

        tarefas = [fazer_requisicao() for _ in range(qtd_requisicoes)]
        respostas = await asyncio.gather(*tarefas)

        fim = time.perf_counter()
        tempo_total = fim - inicio

        assert all(r.status_code == 200 for r in respostas)

        assert tempo_total < 3.5, f"Tempo muito alto: {tempo_total}s"