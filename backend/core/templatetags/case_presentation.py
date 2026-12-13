"""Screen descriptions keyed by the exact reviewed asset, not the case slug."""

from django import template

register = template.Library()

_SCREEN_TITLES = {
    "/assets/projects/meatbot-production-crm/workstation-weighing-b54b50aaec.webp": {
        "ru": "Ввод фактического веса партий сырья",
        "en": "Recording the weight of raw material batches",
        "zh-Hans": "录入各批原料的实际重量",
        "es": "Registro del peso real de los lotes de materia prima",
        "pt-BR": "Registro do peso real dos lotes de matéria-prima",
        "fr": "Saisie du poids réel des lots de matières premières",
        "de": "Erfassung des tatsächlichen Gewichts der Rohstoffchargen",
    },
    "/assets/projects/avito-parts-parser/flower-582ff0ddb7.webp": {
        "ru": "Мониторинг фоновых воркеров в Flower",
        "en": "Monitoring background workers in Flower",
    },
    "/assets/projects/ai-consultant-bitrix-rag/products-220e16ff7f.webp": {
        "ru": "Управление каталогом товаров ассистента",
        "en": "Managing the assistant’s product catalog",
        "zh-Hans": "管理助手使用的商品目录",
        "es": "Gestión del catálogo de productos del asistente",
        "pt-BR": "Gestão do catálogo de produtos do assistente",
        "fr": "Gestion du catalogue de produits de l’assistant",
        "de": "Verwaltung des Produktkatalogs für den Assistenten",
    },
    "/assets/projects/priceflow-ai/upload-preview-0b32496ee2.webp": {
        "ru": "Предпросмотр прайс-листа и сопоставление колонок",
        "en": "Price list preview and column mapping",
        "zh-Hans": "价目表预览与列映射",
        "es": "Vista previa de la lista de precios y asignación de columnas",
        "pt-BR": "Prévia da lista de preços e mapeamento de colunas",
        "fr": "Aperçu de la liste de prix et mise en correspondance des colonnes",
        "de": "Vorschau der Preisliste und Zuordnung der Spalten",
    },
}

_ENLARGE = {
    "ru": "Увеличить изображение",
    "en": "Enlarge image",
    "zh-Hans": "放大图片",
    "es": "Ampliar imagen",
    "pt-BR": "Ampliar imagem",
    "fr": "Agrandir l’image",
    "de": "Bild vergrößern",
}


@register.simple_tag
def cover_title(url, lang, fallback=""):
    return _SCREEN_TITLES.get(url, {}).get(lang, fallback)


@register.simple_tag
def enlarge_image(lang):
    return _ENLARGE.get(lang, _ENLARGE["en"])
