from google import genai
import os
import json
import logging

logger = logging.getLogger(__name__)

class AnalysisEngine:
    def __init__(self):
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    def generate_insights(self, market_data: dict) -> dict:
        """Gera insights com Gemini"""

        summary = self._prepare_summary(market_data)

        prompt = f"""
Voce e um especialista em analise de mercado e precificacao estrategica para o Mercado Livre Brasil.

DADOS DO MERCADO para: {market_data.get('query')}

{summary}

Analise esses dados e forneca sua resposta APENAS como JSON valido, sem texto adicional:
{{
    "recommended_price": <numero inteiro>,
    "price_reasoning": "<string com justificativa>",
    "opportunities": ["<string>", "<string>"],
    "differentiators": ["<string>", "<string>"],
    "risks": ["<string>"],
    "recommendations": ["<string>", "<string>", "<string>"],
    "estimated_sales_per_week": <numero inteiro>,
    "estimated_revenue": "<string>"
}}
"""

        try:
            response = self.client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt
            )
            response_text = response.text

            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            json_str = response_text[start:end]

            insights = json.loads(json_str)
            logger.info("Insights gerados com sucesso via Gemini")
            return insights

        except Exception as e:
            logger.error(f"Erro na analise IA: {e}")
            return self._default_insights(market_data)

    def _prepare_summary(self, market_data: dict) -> str:
        """Prepara resumo legivel para o prompt"""
        stats = market_data.get('statistics', {})

        summary = f"""
ESTATISTICAS:
- Total de anuncios: {market_data.get('total_items')}
- Preco minimo: R$ {stats.get('min_price', 0):.2f}
- Preco maximo: R$ {stats.get('max_price', 0):.2f}
- Preco medio: R$ {stats.get('avg_price', 0):.2f}
- Preco mediano: R$ {stats.get('median_price', 0):.2f}
- Demanda: {market_data.get('demand_level')}
- Saturacao: {market_data.get('saturation_level')}

TOP 5 VENDEDORES:
"""
        for i, seller in enumerate(market_data.get('top_sellers', [])[:5], 1):
            summary += f"\n{i}. Preco medio: R$ {seller.get('avg_price', 0):.2f} | Vendas: {seller.get('sold_quantity', 0)}"

        if market_data.get('variations'):
            summary += "\n\nVARIACOES ENCONTRADAS:"
            for variation, count in market_data.get('variations', {}).items():
                summary += f"\n- {variation}: {count} anuncios"

        return summary

    def _default_insights(self, market_data: dict) -> dict:
        """Fallback se Gemini falhar"""
        stats = market_data.get('statistics', {})
        avg_price = stats.get('avg_price', 0)

        return {
            "recommended_price": int(avg_price * 0.95),
            "price_reasoning": "Preco estrategico 5% abaixo da media para atrair compradores mantendo margem",
            "opportunities": ["Mercado com demanda identificada", "Oportunidade de entrada com preco competitivo"],
            "differentiators": ["Resposta rapida a perguntas", "Descricao detalhada do produto", "Envio rapido"],
            "risks": ["Mercado competitivo com multiplos vendedores"],
            "recommendations": ["Entre com preco estrategico abaixo da media", "Diferencie-se com atendimento rapido", "Monitore concorrencia semanalmente"],
            "estimated_sales_per_week": 3,
            "estimated_revenue": "Depende da sua margem de lucro"
        }
