import requests
import os
import random
from typing import List, Dict
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "https://api.mercadolibre.com"

MOCK_CATALOG = {
    "iphone 13 pro": {
        "base_title": "Apple iPhone 13 Pro",
        "price_range": (4200, 7500),
        "median_price": 5299,
        "variations": {"128GB": 12, "256GB": 18, "512GB": 8, "1TB": 4, "Preto": 10, "Azul": 8, "Branco": 6},
        "demand": "MUITO ALTA",
        "sellers": [
            {"id": 301456, "nickname": "TechStore_BR", "avg_price": 4899, "count": 5, "sold": 342},
            {"id": 402789, "nickname": "iPlaceOficial", "avg_price": 5199, "count": 4, "sold": 287},
            {"id": 198234, "nickname": "MegaCellBR", "avg_price": 4750, "count": 6, "sold": 215},
            {"id": 556123, "nickname": "AppleWorldBrasil", "avg_price": 5499, "count": 3, "sold": 178},
            {"id": 887412, "nickname": "CelularImportado", "avg_price": 4599, "count": 4, "sold": 156},
        ],
        "items": [
            {"title": "Apple iPhone 13 Pro 256GB Grafite", "price": 4899, "sold": 342, "avail": 15},
            {"title": "Apple iPhone 13 Pro 128GB Azul Sierra", "price": 4599, "sold": 287, "avail": 8},
            {"title": "Apple iPhone 13 Pro 256GB Prata", "price": 5199, "sold": 215, "avail": 22},
            {"title": "Apple iPhone 13 Pro 512GB Dourado", "price": 5899, "sold": 178, "avail": 5},
            {"title": "Apple iPhone 13 Pro 256GB Preto", "price": 4750, "sold": 156, "avail": 12},
            {"title": "Apple iPhone 13 Pro 1TB Grafite", "price": 6899, "sold": 89, "avail": 3},
            {"title": "Apple iPhone 13 Pro 128GB Azul Sierra Novo Lacrado", "price": 4299, "sold": 134, "avail": 18},
            {"title": "Apple iPhone 13 Pro 256GB Grafite c/ NF", "price": 5099, "sold": 98, "avail": 7},
            {"title": "Apple iPhone 13 Pro 512GB Prata Anatel", "price": 6199, "sold": 67, "avail": 4},
            {"title": "Apple iPhone 13 Pro 128GB Preto Vitrine", "price": 4200, "sold": 245, "avail": 30},
            {"title": "Apple iPhone 13 Pro 256GB Azul Sierra Lacrado", "price": 5350, "sold": 112, "avail": 9},
            {"title": "Apple iPhone 13 Pro 256GB Dourado Open Box", "price": 4650, "sold": 87, "avail": 6},
            {"title": "Apple iPhone 13 Pro Max 256GB Grafite", "price": 5999, "sold": 198, "avail": 11},
            {"title": "Apple iPhone 13 Pro 128GB Verde Alpino", "price": 4450, "sold": 76, "avail": 14},
            {"title": "Apple iPhone 13 Pro 512GB Preto c/ Garantia", "price": 6350, "sold": 45, "avail": 2},
            {"title": "Apple iPhone 13 Pro 256GB Grafite Semi Novo", "price": 4399, "sold": 167, "avail": 20},
            {"title": "Apple iPhone 13 Pro 1TB Prata Lacrado", "price": 7200, "sold": 23, "avail": 1},
            {"title": "Apple iPhone 13 Pro 128GB Grafite Desbloqueado", "price": 4550, "sold": 134, "avail": 16},
            {"title": "Apple iPhone 13 Pro 256GB Azul c/ Acessorios", "price": 5450, "sold": 56, "avail": 8},
            {"title": "Apple iPhone 13 Pro 512GB Dourado Anatel", "price": 6500, "sold": 34, "avail": 3},
        ],
    },
    "samsung galaxy": {
        "base_title": "Samsung Galaxy S24",
        "price_range": (2800, 5200),
        "median_price": 3699,
        "variations": {"128GB": 15, "256GB": 20, "512GB": 5, "Preto": 14, "Branco": 8, "Azul": 6, "Vermelho": 3},
        "demand": "ALTA",
        "sellers": [
            {"id": 112233, "nickname": "SamsungOficial", "avg_price": 3899, "count": 8, "sold": 567},
            {"id": 445566, "nickname": "GalaxyStoreBR", "avg_price": 3599, "count": 6, "sold": 423},
            {"id": 778899, "nickname": "TechMobile_SP", "avg_price": 3450, "count": 5, "sold": 312},
            {"id": 334455, "nickname": "CelularBarato", "avg_price": 3299, "count": 7, "sold": 256},
            {"id": 667788, "nickname": "ImportDigital", "avg_price": 3199, "count": 4, "sold": 189},
        ],
        "items": [
            {"title": "Samsung Galaxy S24 256GB Preto 5G", "price": 3599, "sold": 567, "avail": 25},
            {"title": "Samsung Galaxy S24 128GB Violeta", "price": 3199, "sold": 423, "avail": 18},
            {"title": "Samsung Galaxy S24 256GB Azul Cobalto", "price": 3699, "sold": 312, "avail": 12},
            {"title": "Samsung Galaxy S24 Ultra 512GB Preto Titanio", "price": 5199, "sold": 256, "avail": 5},
            {"title": "Samsung Galaxy S24 128GB Amarelo", "price": 2899, "sold": 189, "avail": 30},
            {"title": "Samsung Galaxy S24+ 256GB Preto", "price": 4299, "sold": 178, "avail": 8},
            {"title": "Samsung Galaxy S24 256GB Cinza", "price": 3499, "sold": 145, "avail": 15},
            {"title": "Samsung Galaxy S24 128GB Preto c/ NF", "price": 3099, "sold": 234, "avail": 20},
            {"title": "Samsung Galaxy S24 Ultra 256GB Cinza Titanio", "price": 4899, "sold": 123, "avail": 6},
            {"title": "Samsung Galaxy S24 256GB Violeta Lacrado", "price": 3650, "sold": 98, "avail": 10},
            {"title": "Samsung Galaxy S24 128GB Azul Desbloqueado", "price": 2999, "sold": 167, "avail": 22},
            {"title": "Samsung Galaxy S24+ 512GB Violeta", "price": 4599, "sold": 67, "avail": 4},
            {"title": "Samsung Galaxy S24 256GB Amarelo Open Box", "price": 3299, "sold": 89, "avail": 7},
            {"title": "Samsung Galaxy S24 128GB Cinza Semi Novo", "price": 2800, "sold": 156, "avail": 28},
            {"title": "Samsung Galaxy S24 Ultra 1TB Preto Titanio", "price": 5899, "sold": 34, "avail": 2},
            {"title": "Samsung Galaxy S24 256GB Preto Anatel", "price": 3799, "sold": 78, "avail": 9},
            {"title": "Samsung Galaxy S24 128GB Violeta c/ Garantia", "price": 3150, "sold": 112, "avail": 14},
            {"title": "Samsung Galaxy S24+ 256GB Azul Cobalto", "price": 4199, "sold": 56, "avail": 6},
            {"title": "Samsung Galaxy S24 256GB Cinza c/ Acessorios", "price": 3550, "sold": 45, "avail": 11},
            {"title": "Samsung Galaxy S24 128GB Amarelo Lacrado NF", "price": 2950, "sold": 134, "avail": 19},
        ],
    },
    "airpods pro": {
        "base_title": "Apple AirPods Pro 2",
        "price_range": (1200, 2500),
        "median_price": 1799,
        "variations": {"Branco": 35, "Padrao": 15},
        "demand": "MUITO ALTA",
        "sellers": [
            {"id": 901234, "nickname": "AppleAudioBR", "avg_price": 1699, "count": 6, "sold": 890},
            {"id": 567890, "nickname": "SoundTech_SP", "avg_price": 1599, "count": 5, "sold": 654},
            {"id": 234567, "nickname": "FoneOriginal", "avg_price": 1799, "count": 4, "sold": 432},
            {"id": 890123, "nickname": "iAcessorios", "avg_price": 1899, "count": 3, "sold": 321},
            {"id": 456789, "nickname": "TechAudioBrasil", "avg_price": 1549, "count": 5, "sold": 278},
        ],
        "items": [
            {"title": "Apple AirPods Pro 2 USB-C Lacrado", "price": 1699, "sold": 890, "avail": 40},
            {"title": "Apple AirPods Pro 2a Geracao c/ MagSafe", "price": 1599, "sold": 654, "avail": 25},
            {"title": "Apple AirPods Pro 2 Original Apple", "price": 1799, "sold": 432, "avail": 18},
            {"title": "Apple AirPods Pro 2 USB-C Novo NF", "price": 1899, "sold": 321, "avail": 12},
            {"title": "Apple AirPods Pro 2 Branco Lacrado Anatel", "price": 1549, "sold": 278, "avail": 30},
            {"title": "Apple AirPods Pro 2 c/ Cancelamento Ruido", "price": 1750, "sold": 234, "avail": 15},
            {"title": "Apple AirPods Pro 2 USB-C Garantia Apple", "price": 2099, "sold": 156, "avail": 8},
            {"title": "Apple AirPods Pro 2 Semi Novo", "price": 1299, "sold": 345, "avail": 35},
            {"title": "Apple AirPods Pro 2 Lacrado Original", "price": 1649, "sold": 198, "avail": 20},
            {"title": "Apple AirPods Pro 2 c/ Gravacao Gratis", "price": 1950, "sold": 87, "avail": 6},
            {"title": "Apple AirPods Pro 2 USB-C Open Box", "price": 1399, "sold": 267, "avail": 22},
            {"title": "Apple AirPods Pro 2 Branco c/ Case Extra", "price": 1850, "sold": 123, "avail": 9},
            {"title": "Apple AirPods Pro 2 Vitrine Perfeito Estado", "price": 1200, "sold": 456, "avail": 45},
            {"title": "Apple AirPods Pro 2 Importado Original", "price": 1499, "sold": 189, "avail": 16},
            {"title": "Apple AirPods Pro 2 USB-C MagSafe NF", "price": 1999, "sold": 67, "avail": 4},
            {"title": "Apple AirPods Pro 2 Novo Garantia 1 Ano", "price": 1799, "sold": 145, "avail": 11},
            {"title": "Apple AirPods Pro 2 Pronta Entrega SP", "price": 1650, "sold": 178, "avail": 14},
            {"title": "Apple AirPods Pro 2 USB-C Desbloqueado", "price": 1729, "sold": 98, "avail": 7},
            {"title": "Apple AirPods Pro 2 Lacrado Apple Store", "price": 2299, "sold": 34, "avail": 2},
            {"title": "Apple AirPods Pro 2 c/ NF Garantia", "price": 1849, "sold": 112, "avail": 10},
        ],
    },
    "cadeira gamer": {
        "base_title": "Cadeira Gamer Reclinavel",
        "price_range": (450, 2800),
        "median_price": 899,
        "variations": {"Preto": 18, "Vermelho": 12, "Azul": 8, "Branco": 5, "Padrao": 7},
        "demand": "ALTA",
        "sellers": [
            {"id": 111222, "nickname": "GamerZoneBR", "avg_price": 799, "count": 8, "sold": 234},
            {"id": 333444, "nickname": "MoveisGamer", "avg_price": 899, "count": 6, "sold": 189},
            {"id": 555666, "nickname": "ThunderSeatBR", "avg_price": 1099, "count": 5, "sold": 156},
            {"id": 777888, "nickname": "CadeiraTop_SP", "avg_price": 699, "count": 7, "sold": 134},
            {"id": 999000, "nickname": "OficialXT_Racer", "avg_price": 1299, "count": 4, "sold": 98},
        ],
        "items": [
            {"title": "Cadeira Gamer Reclinavel 180 Preto/Vermelho", "price": 799, "sold": 234, "avail": 50},
            {"title": "Cadeira Gamer XT Racer Reclinavel Preta", "price": 1299, "sold": 189, "avail": 15},
            {"title": "Cadeira Gamer Ergonomica com Apoio Lombar", "price": 899, "sold": 156, "avail": 30},
            {"title": "Cadeira Gamer Escritorio Giratoria Azul", "price": 599, "sold": 134, "avail": 40},
            {"title": "Cadeira Gamer Premium Couro PU Branca", "price": 1099, "sold": 98, "avail": 12},
            {"title": "Cadeira Gamer Reclinavel com Apoio de Pe", "price": 949, "sold": 87, "avail": 25},
            {"title": "Cadeira Gamer DT3 Sports Elise Preta", "price": 1599, "sold": 76, "avail": 8},
            {"title": "Cadeira Gamer Barata Escritorio Vermelha", "price": 499, "sold": 267, "avail": 60},
            {"title": "Cadeira Gamer MX5 Reclinavel Preta/Azul", "price": 699, "sold": 145, "avail": 35},
            {"title": "Cadeira Gamer Thunderx3 BC3 Preta", "price": 1899, "sold": 56, "avail": 5},
            {"title": "Cadeira Gamer com Massageador Lombar", "price": 1199, "sold": 67, "avail": 10},
            {"title": "Cadeira Gamer Giratoria 360 Vermelha", "price": 549, "sold": 198, "avail": 45},
            {"title": "Cadeira Gamer Reclinavel c/ Descanso Bracos", "price": 749, "sold": 123, "avail": 28},
            {"title": "Cadeira Gamer Pro Series Preta/Verde", "price": 999, "sold": 89, "avail": 18},
            {"title": "Cadeira Gamer Cougar Armor Preta", "price": 2199, "sold": 34, "avail": 3},
            {"title": "Cadeira Gamer Escritorio Ergonomica Rosa", "price": 650, "sold": 156, "avail": 32},
            {"title": "Cadeira Gamer Reclinavel 150kg Preta", "price": 850, "sold": 112, "avail": 20},
            {"title": "Cadeira Gamer com LED RGB Preta", "price": 1399, "sold": 45, "avail": 7},
            {"title": "Cadeira Gamer Simples Giratoria Azul", "price": 450, "sold": 234, "avail": 55},
            {"title": "Cadeira Gamer Premium c/ Apoio Cervical", "price": 2800, "sold": 12, "avail": 2},
        ],
    },
    "teclado mecanico": {
        "base_title": "Teclado Mecanico RGB",
        "price_range": (120, 1200),
        "median_price": 299,
        "variations": {"Preto": 20, "Branco": 10, "Azul": 5, "Padrao": 15},
        "demand": "MEDIA",
        "sellers": [
            {"id": 121212, "nickname": "KeyboardBR", "avg_price": 279, "count": 7, "sold": 145},
            {"id": 343434, "nickname": "GamerPerifericosSP", "avg_price": 349, "count": 5, "sold": 112},
            {"id": 565656, "nickname": "TechInputs", "avg_price": 199, "count": 8, "sold": 98},
            {"id": 787878, "nickname": "MecanicoStore", "avg_price": 449, "count": 4, "sold": 78},
            {"id": 909090, "nickname": "RedDragonBR", "avg_price": 189, "count": 6, "sold": 167},
        ],
        "items": [
            {"title": "Teclado Mecanico Gamer RGB Switch Blue", "price": 199, "sold": 145, "avail": 40},
            {"title": "Teclado Mecanico Redragon Kumara RGB", "price": 189, "sold": 167, "avail": 35},
            {"title": "Teclado Mecanico 60% Compact RGB Preto", "price": 249, "sold": 112, "avail": 25},
            {"title": "Teclado Mecanico HyperX Alloy Origins", "price": 499, "sold": 98, "avail": 10},
            {"title": "Teclado Mecanico Switch Red Hot Swap", "price": 349, "sold": 78, "avail": 15},
            {"title": "Teclado Mecanico Gamer Barato RGB Preto", "price": 129, "sold": 234, "avail": 50},
            {"title": "Teclado Mecanico Logitech G Pro RGB", "price": 899, "sold": 45, "avail": 5},
            {"title": "Teclado Mecanico TKL 80% Switch Brown", "price": 279, "sold": 89, "avail": 20},
            {"title": "Teclado Mecanico RGB Branco Switch Red", "price": 299, "sold": 67, "avail": 18},
            {"title": "Teclado Mecanico Gamer Fortrek K7 RGB", "price": 159, "sold": 178, "avail": 45},
            {"title": "Teclado Mecanico Razer BlackWidow V4", "price": 1099, "sold": 23, "avail": 3},
            {"title": "Teclado Mecanico 65% Wireless Branco", "price": 399, "sold": 56, "avail": 12},
            {"title": "Teclado Mecanico Switch Outemu Blue ABNT2", "price": 179, "sold": 134, "avail": 30},
            {"title": "Teclado Mecanico Corsair K65 RGB Mini", "price": 699, "sold": 34, "avail": 6},
            {"title": "Teclado Mecanico Gamer c/ Apoio Pulso", "price": 259, "sold": 98, "avail": 22},
            {"title": "Teclado Mecanico Royal Kludge RK61 Branco", "price": 219, "sold": 87, "avail": 28},
            {"title": "Teclado Mecanico Full Size 104 Teclas RGB", "price": 239, "sold": 76, "avail": 20},
            {"title": "Teclado Mecanico Preto Switch Gateron", "price": 329, "sold": 45, "avail": 10},
            {"title": "Teclado Mecanico Barato ABNT2 Preto", "price": 120, "sold": 256, "avail": 60},
            {"title": "Teclado Mecanico Premium Ducky One 3", "price": 1200, "sold": 12, "avail": 2},
        ],
    },
}


def _find_mock(query: str) -> dict:
    """Encontra o mock mais proximo da query"""
    q = query.lower()
    for key, data in MOCK_CATALOG.items():
        if key in q or any(word in q for word in key.split()):
            return data
    return None


class MarketResearcher:
    def __init__(self, access_token: str):
        self.token = access_token
        self.use_mock = not access_token or access_token == "seu_token_mercado_livre_aqui"
        if self.use_mock:
            logger.info("Modo DEMO ativo (sem token ML)")
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

    def search_products(self, query: str, limit: int = 50) -> List[Dict]:
        """Busca produtos similares no Mercado Libre"""
        if self.use_mock:
            return self._mock_search(query)

        try:
            logger.info(f"Buscando: {query}")
            response = requests.get(
                f"{BASE_URL}/sites/MLB/search",
                params={"q": query, "limit": min(limit, 50), "sort": "price_asc"},
                timeout=10
            )
            response.raise_for_status()
            results = response.json().get('results', [])
            logger.info(f"{len(results)} produtos encontrados")
            return results
        except Exception as e:
            logger.error(f"Erro ao buscar: {e}")
            return self._mock_search(query)

    def _mock_search(self, query: str) -> List[Dict]:
        """Retorna dados mockados"""
        mock = _find_mock(query)
        if not mock:
            return []

        results = []
        for i, item in enumerate(mock["items"]):
            results.append({
                "id": f"MLB{random.randint(1000000000, 9999999999)}",
                "title": item["title"],
                "price": item["price"],
                "condition": "new",
                "seller": {
                    "id": mock["sellers"][i % len(mock["sellers"])]["id"],
                    "nickname": mock["sellers"][i % len(mock["sellers"])]["nickname"],
                },
                "sold_quantity": item["sold"],
                "available_quantity": item["avail"],
                "permalink": "#",
                "thumbnail": "",
            })
        return results

    def get_item_details(self, item_id: str) -> Dict:
        """Obtem detalhes de um item"""
        if self.use_mock:
            return {}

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
            return {"error": "Nenhum produto encontrado. Tente: iPhone 13 Pro, Samsung Galaxy, AirPods Pro, Cadeira Gamer, Teclado Mecanico"}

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

                sold_qty = item.get('sold_quantity', 0)
                avail_qty = item.get('available_quantity', 0)

                if not self.use_mock:
                    detail = self.get_item_details(item_id)
                    sold_qty = detail.get('sold_quantity', sold_qty)
                    avail_qty = detail.get('available_quantity', avail_qty)

                item_info = {
                    "id": item_id,
                    "title": title,
                    "price": price,
                    "condition": item.get('condition'),
                    "seller_id": seller_id,
                    "seller_nickname": item.get('seller', {}).get('nickname'),
                    "sold_quantity": sold_qty,
                    "available_quantity": avail_qty,
                    "permalink": item.get('permalink'),
                    "thumbnail": item.get('thumbnail')
                }

                items_data.append(item_info)

                if seller_id:
                    sellers[seller_id]["count"] += 1
                    sellers[seller_id]["prices"].append(price)
                    sellers[seller_id]["sold"] += sold_qty
                    sellers[seller_id]["nickname"] = item.get('seller', {}).get('nickname', '')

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
            "saturation_level": self._calculate_saturation(len(items_data)),
            "demo_mode": self.use_mock
        }

        return analysis

    def _extract_variation(self, title: str) -> str:
        """Extrai variacao do titulo"""
        title_upper = title.upper()
        keywords = {
            '128GB': '128GB', '256GB': '256GB', '512GB': '512GB', '1TB': '1TB',
            'PRETO': 'Preto', 'BLACK': 'Preto', 'GRAFITE': 'Preto',
            'BRANCO': 'Branco', 'WHITE': 'Branco', 'PRATA': 'Branco',
            'AZUL': 'Azul', 'BLUE': 'Azul',
            'VERMELHO': 'Vermelho', 'RED': 'Vermelho',
            'DOURADO': 'Dourado', 'GOLD': 'Dourado',
            'VERDE': 'Verde', 'ROSA': 'Rosa', 'VIOLETA': 'Violeta',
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
                "nickname": stats.get("nickname", ""),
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
