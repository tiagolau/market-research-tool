import requests
import os
from typing import List, Dict
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "https://api.mercadolibre.com"

class MarketResearcher:
    def __init__(self, access_token: str):
        self.token = access_token
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

    def search_products(self, query: str, limit: int = 50) -> List[Dict]:
        """Busca produtos similares no Mercado Libre"""
        try:
            logger.info(f"Buscando: {query}")

            response = requests.get(
                f"{BASE_URL}/sites/MLB/search",
                params={
                    "q": query,
                    "limit": min(limit, 50),
                    "sort": "price_asc"
                },
                timeout=10
            )
            response.raise_for_status()

            results = response.json().get('results', [])
            logger.info(f"{len(results)} produtos encontrados")

            return results

        except Exception as e:
            logger.error(f"Erro ao buscar: {e}")
            return []

    def get_item_details(self, item_id: str) -> Dict:
        """Obtem detalhes de um item"""
        try:
            response = requests.get(
                f"{BASE_URL}/items/{item_id}",
                headers=self.headers,
                timeout=5
            )
            response.raise_for_status()
            return response.json()

        except Exception as e:
            logger.warning(f"Erro ao obter detalhes de {item_id}: {e}")
            return {}

    def analyze_search_results(self, query: str) -> Dict:
        """Analise completa dos resultados"""
        results = self.search_products(query, limit=50)

        if not results:
            return {"error": "Nenhum produto encontrado"}

        prices = []
        items_data = []
        variations = defaultdict(int)
        sellers = defaultdict(lambda: {"count": 0, "prices": [], "sold": 0})

        for item in results:
            try:
                item_id = item.get('id')
                price = item.get('price', 0)
                title = item.get('title', '')
                seller_id = item.get('seller', {}).get('id')

                prices.append(price)

                detail = self.get_item_details(item_id)

                item_info = {
                    "id": item_id,
                    "title": title,
                    "price": price,
                    "condition": item.get('condition'),
                    "seller_id": seller_id,
                    "seller_nickname": item.get('seller', {}).get('nickname'),
                    "sold_quantity": detail.get('sold_quantity', 0),
                    "available_quantity": detail.get('available_quantity', 0),
                    "permalink": item.get('permalink'),
                    "thumbnail": item.get('thumbnail')
                }

                items_data.append(item_info)

                if seller_id:
                    sellers[seller_id]["count"] += 1
                    sellers[seller_id]["prices"].append(price)
                    sellers[seller_id]["sold"] += detail.get('sold_quantity', 0)

                variation = self._extract_variation(title)
                variations[variation] += 1

            except Exception as e:
                logger.warning(f"Erro ao processar item: {e}")
                continue

        prices.sort()

        analysis = {
            "query": query,
            "total_items": len(items_data),
            "statistics": {
                "min_price": min(prices) if prices else 0,
                "max_price": max(prices) if prices else 0,
                "avg_price": sum(prices) / len(prices) if prices else 0,
                "median_price": prices[len(prices) // 2] if prices else 0,
                "price_range": (max(prices) - min(prices)) if prices else 0
            },
            "variations": dict(variations),
            "top_sellers": self._get_top_sellers(sellers),
            "items": items_data[:20],
            "demand_level": self._calculate_demand(items_data),
            "saturation_level": self._calculate_saturation(len(items_data))
        }

        return analysis

    def _extract_variation(self, title: str) -> str:
        """Extrai variacao do titulo"""
        title_upper = title.upper()

        keywords = {
            '128GB': '128GB', '256GB': '256GB',
            '512GB': '512GB', '1TB': '1TB',
            'PRETO': 'Preto', 'BLACK': 'Preto',
            'BRANCO': 'Branco', 'WHITE': 'Branco',
            'AZUL': 'Azul', 'BLUE': 'Azul',
            'VERMELHO': 'Vermelho', 'RED': 'Vermelho',
        }

        for key, value in keywords.items():
            if key in title_upper:
                return value

        return 'Padrao'

    def _get_top_sellers(self, sellers: dict, top_n: int = 5) -> List[Dict]:
        """Ordena top sellers por vendas"""
        sorted_sellers = sorted(
            sellers.items(),
            key=lambda x: x[1]["sold"],
            reverse=True
        )[:top_n]

        result = []
        for seller_id, stats in sorted_sellers:
            result.append({
                "seller_id": seller_id,
                "count": stats["count"],
                "avg_price": sum(stats["prices"]) / len(stats["prices"]),
                "sold_quantity": stats["sold"]
            })

        return result

    def _calculate_demand(self, items: List[Dict]) -> str:
        """Calcula demanda"""
        total_sold = sum(item.get('sold_quantity', 0) for item in items)
        avg_sold = total_sold / len(items) if items else 0

        if avg_sold > 50:
            return "MUITO ALTA"
        elif avg_sold > 20:
            return "ALTA"
        elif avg_sold > 5:
            return "MEDIA"
        else:
            return "BAIXA"

    def _calculate_saturation(self, num_items: int) -> str:
        """Calcula saturacao"""
        if num_items > 100:
            return "MUITO SATURADO"
        elif num_items > 50:
            return "SATURADO"
        elif num_items > 20:
            return "MODERADO"
        else:
            return "POUCO SATURADO"
