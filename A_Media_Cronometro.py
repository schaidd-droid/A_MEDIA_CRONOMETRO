#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A Media Presenter — Cronômetro & Relógio (standalone completo)

• Dígitos clicáveis, PVW, roteamento, cores/fontes, blackout
• PVW CAPTURA 1920x1080: câmera/placa, imagem, cor de fundo
• Overlay cronômetro/relógio sobre a captura (2º layer)
• Saídas externas em canvas lógico 1920x1080 (não estoura fonte)
"""

from __future__ import annotations

import os
import sys
import math
from datetime import datetime
import time
import json
import queue
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


# ---------------------------------------------------------------------------
# Idiomas (dia da semana) — sem dependências externas
# ---------------------------------------------------------------------------
LANG_PACKS = {
    "pt": {
        "name": "Português",
        "months": ["", "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO",
                   "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"],
        "months_lower": ["", "janeiro", "fevereiro", "março", "abril", "maio", "junho",
                         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
        "weekdays_short": ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"],
        "weekdays_mini": ["S", "T", "Q", "Q", "S", "S", "D"],
        "weekdays_full": [
            "SEGUNDA-FEIRA", "TERÇA-FEIRA", "QUARTA-FEIRA", "QUINTA-FEIRA",
            "SEXTA-FEIRA", "SÁBADO", "DOMINGO",
        ],
        "of": "de",
    },
    "en": {
        "name": "English",
        "months": ["", "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
                   "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"],
        "months_lower": ["", "January", "February", "March", "April", "May", "June",
                         "July", "August", "September", "October", "November", "December"],
        "weekdays_short": ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"],
        "weekdays_mini": ["M", "T", "W", "T", "F", "S", "S"],
        "weekdays_full": [
            "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY",
            "FRIDAY", "SATURDAY", "SUNDAY",
        ],
        "of": "of",
    },
    "es": {
        "name": "Español",
        "months": ["", "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
                   "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"],
        "months_lower": ["", "enero", "febrero", "marzo", "abril", "mayo", "junio",
                         "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
        "weekdays_short": ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"],
        "weekdays_mini": ["L", "M", "X", "J", "V", "S", "D"],
        "weekdays_full": [
            "LUNES", "MARTES", "MIÉRCOLES", "JUEVES",
            "VIERNES", "SÁBADO", "DOMINGO",
        ],
        "of": "de",
    },
    "fr": {
        "name": "Français",
        "months": ["", "JANVIER", "FÉVRIER", "MARS", "AVRIL", "MAI", "JUIN",
                   "JUILLET", "AOÛT", "SEPTEMBRE", "OCTOBRE", "NOVEMBRE", "DÉCEMBRE"],
        "months_lower": ["", "janvier", "février", "mars", "avril", "mai", "juin",
                         "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
        "weekdays_short": ["LUN", "MAR", "MER", "JEU", "VEN", "SAM", "DIM"],
        "weekdays_mini": ["L", "M", "M", "J", "V", "S", "D"],
        "weekdays_full": [
            "LUNDI", "MARDI", "MERCREDI", "JEUDI",
            "VENDREDI", "SAMEDI", "DIMANCHE",
        ],
        "of": "de",
    },
    "de": {
        "name": "Deutsch",
        "months": ["", "JANUAR", "FEBRUAR", "MÄRZ", "APRIL", "MAI", "JUNI",
                   "JULI", "AUGUST", "SEPTEMBER", "OKTOBER", "NOVEMBER", "DEZEMBER"],
        "months_lower": ["", "Januar", "Februar", "März", "April", "Mai", "Juni",
                         "Juli", "August", "September", "Oktober", "November", "Dezember"],
        "weekdays_short": ["MO", "DI", "MI", "DO", "FR", "SA", "SO"],
        "weekdays_mini": ["M", "D", "M", "D", "F", "S", "S"],
        "weekdays_full": [
            "MONTAG", "DIENSTAG", "MITTWOCH", "DONNERSTAG",
            "FREITAG", "SAMSTAG", "SONNTAG",
        ],
        "of": "",
    },
    "it": {
        "name": "Italiano",
        "months": ["", "GENNAIO", "FEBBRAIO", "MARZO", "APRILE", "MAGGIO", "GIUGNO",
                   "LUGLIO", "AGOSTO", "SETTEMBRE", "OTTOBRE", "NOVEMBRE", "DICEMBRE"],
        "months_lower": ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
                         "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
        "weekdays_short": ["LUN", "MAR", "MER", "GIO", "VEN", "SAB", "DOM"],
        "weekdays_mini": ["L", "M", "M", "G", "V", "S", "D"],
        "weekdays_full": [
            "LUNEDÌ", "MARTEDÌ", "MERCOLEDÌ", "GIOVEDÌ",
            "VENERDÌ", "SABATO", "DOMENICA",
        ],
        "of": "di",
    },
    "zh": {
        "name": "中文",
        "months": ["", "一月", "二月", "三月", "四月", "五月", "六月",
                   "七月", "八月", "九月", "十月", "十一月", "十二月"],
        "months_lower": ["", "一月", "二月", "三月", "四月", "五月", "六月",
                         "七月", "八月", "九月", "十月", "十一月", "十二月"],
        "weekdays_short": ["一", "二", "三", "四", "五", "六", "日"],
        "weekdays_mini": ["一", "二", "三", "四", "五", "六", "日"],
        "weekdays_full": [
            "星期一", "星期二", "星期三", "星期四",
            "星期五", "星期六", "星期日",
        ],
        "of": "",
    },
}


def lang_pack(code):
    return LANG_PACKS.get(code) or LANG_PACKS["pt"]


# Textos de sistema / overlay por idioma
SYSTEM_STRINGS = {
    "pt": {
        "expired": "TEMPO ESGOTADO",
        "aviso_ph": "Escreva aqui… aparece no PVW e no telão",
        "cap_ph": "Texto da captura — parágrafos, quebra automática…",
        "aviso_default": "AVISO",
    },
    "en": {
        "expired": "TIME'S UP",
        "aviso_ph": "Type here… shows on PVW and screen",
        "cap_ph": "Capture text — paragraphs, auto wrap…",
        "aviso_default": "NOTICE",
    },
    "es": {
        "expired": "TIEMPO AGOTADO",
        "aviso_ph": "Escriba aquí… aparece en PVW y pantalla",
        "cap_ph": "Texto de captura — párrafos, ajuste automático…",
        "aviso_default": "AVISO",
    },
    "fr": {
        "expired": "TEMPS ÉCOULÉ",
        "aviso_ph": "Écrivez ici… s'affiche sur PVW et écran",
        "cap_ph": "Texte capture — paragraphes, retour auto…",
        "aviso_default": "AVIS",
    },
    "de": {
        "expired": "ZEIT ABGELAUFEN",
        "aviso_ph": "Hier tippen… erscheint auf PVW und Leinwand",
        "cap_ph": "Capture-Text — Absätze, automatischer Umbruch…",
        "aviso_default": "HINWEIS",
    },
    "it": {
        "expired": "TEMPO SCADUTO",
        "aviso_ph": "Scrivi qui… appare su PVW e schermo",
        "cap_ph": "Testo cattura — paragrafi, a capo automatico…",
        "aviso_default": "AVVISO",
    },
    "zh": {
        "expired": "时间到",
        "aviso_ph": "在此输入…显示在预览和大屏",
        "cap_ph": "采集文字 — 段落自动换行…",
        "aviso_default": "提示",
    },
}


def sys_str(code, key):
    pack = SYSTEM_STRINGS.get(code) or SYSTEM_STRINGS["pt"]
    return pack.get(key) or SYSTEM_STRINGS["pt"].get(key, key)


# Códigos de idioma → Google Translate
_LANG_GT = {
    "pt": "pt", "en": "en", "es": "es", "fr": "fr",
    "de": "de", "it": "it", "zh": "zh-CN",
}


# ---------------------------------------------------------------------------
# Tradução OFFLINE (frases comuns) + online como reforço
# ---------------------------------------------------------------------------
_OFFLINE_PHRASES = {
    # chave canônica em português → traduções
    "intervalo": {
        "pt": "INTERVALO", "en": "INTERMISSION", "es": "INTERVALO",
        "fr": "ENTRACTE", "de": "PAUSE", "it": "INTERVALLO", "zh": "休息",
    },
    "intervalo de 5 minutos": {
        "pt": "INTERVALO DE 5 MINUTOS", "en": "5 MINUTE BREAK", "es": "INTERVALO DE 5 MINUTOS",
        "fr": "PAUSE DE 5 MINUTES", "de": "5 MINUTEN PAUSE", "it": "PAUSA DI 5 MINUTI", "zh": "休息5分钟",
    },
    "intervalo de 10 minutos": {
        "pt": "INTERVALO DE 10 MINUTOS", "en": "10 MINUTE BREAK", "es": "INTERVALO DE 10 MINUTOS",
        "fr": "PAUSE DE 10 MINUTES", "de": "10 MINUTEN PAUSE", "it": "PAUSA DI 10 MINUTI", "zh": "休息10分钟",
    },
    "intervalo de 15 minutos": {
        "pt": "INTERVALO DE 15 MINUTOS", "en": "15 MINUTE BREAK", "es": "INTERVALO DE 15 MINUTOS",
        "fr": "PAUSE DE 15 MINUTES", "de": "15 MINUTEN PAUSE", "it": "PAUSA DI 15 MINUTI", "zh": "休息15分钟",
    },
    "bem-vindos": {
        "pt": "BEM-VINDOS", "en": "WELCOME", "es": "BIENVENIDOS",
        "fr": "BIENVENUE", "de": "WILLKOMMEN", "it": "BENVENUTI", "zh": "欢迎",
    },
    "bem vindos": {
        "pt": "BEM-VINDOS", "en": "WELCOME", "es": "BIENVENIDOS",
        "fr": "BIENVENUE", "de": "WILLKOMMEN", "it": "BENVENUTI", "zh": "欢迎",
    },
    "seja bem-vindo": {
        "pt": "SEJA BEM-VINDO", "en": "WELCOME", "es": "SEA BIENVENIDO",
        "fr": "SOYEZ LES BIENVENUS", "de": "HERZLICH WILLKOMMEN", "it": "BENVENUTO", "zh": "欢迎",
    },
    "culto": {
        "pt": "CULTO", "en": "SERVICE", "es": "CULTO",
        "fr": "CULTE", "de": "GOTTESDIENST", "it": "CULTO", "zh": "礼拜",
    },
    "oração": {
        "pt": "ORAÇÃO", "en": "PRAYER", "es": "ORACIÓN",
        "fr": "PRIÈRE", "de": "GEBET", "it": "PREGHIERA", "zh": "祷告",
    },
    "oracao": {
        "pt": "ORAÇÃO", "en": "PRAYER", "es": "ORACIÓN",
        "fr": "PRIÈRE", "de": "GEBET", "it": "PREGHIERA", "zh": "祷告",
    },
    "louvor": {
        "pt": "LOUVOR", "en": "PRAISE", "es": "ALABANZA",
        "fr": "LOUANGE", "de": "LOBPREIS", "it": "LODE", "zh": "赞美",
    },
    "oferta": {
        "pt": "OFERTA", "en": "OFFERING", "es": "OFRENDA",
        "fr": "OFFRANDE", "de": "OPFERGABE", "it": "OFFERTA", "zh": "奉献",
    },
    "dízimo": {
        "pt": "DÍZIMO", "en": "TITHE", "es": "DIEZMO",
        "fr": "DÎME", "de": "ZEHNTE", "it": "DECIMA", "zh": "十一奉献",
    },
    "mensagem": {
        "pt": "MENSAGEM", "en": "MESSAGE", "es": "MENSAJE",
        "fr": "MESSAGE", "de": "BOTSCHAFT", "it": "MESSAGGIO", "zh": "信息",
    },
    "pregação": {
        "pt": "PREGAÇÃO", "en": "SERMON", "es": "PREDICACIÓN",
        "fr": "PRÉDICATION", "de": "PREDIGT", "it": "PREDICA", "zh": "讲道",
    },
    "tempo esgotado": {
        "pt": "TEMPO ESGOTADO", "en": "TIME'S UP", "es": "TIEMPO AGOTADO",
        "fr": "TEMPS ÉCOULÉ", "de": "ZEIT ABGELAUFEN", "it": "TEMPO SCADUTO", "zh": "时间到",
    },
    "aguarde": {
        "pt": "AGUARDE", "en": "PLEASE WAIT", "es": "ESPERE",
        "fr": "VEUILLEZ PATIENTER", "de": "BITTE WARTEN", "it": "ATTENDERE", "zh": "请稍候",
    },
    "silêncio": {
        "pt": "SILÊNCIO", "en": "SILENCE", "es": "SILENCIO",
        "fr": "SILENCE", "de": "STILLE", "it": "SILENZIO", "zh": "安静",
    },
    "silencio": {
        "pt": "SILÊNCIO", "en": "SILENCE", "es": "SILENCIO",
        "fr": "SILENCE", "de": "STILLE", "it": "SILENZIO", "zh": "安静",
    },
    "bom dia": {
        "pt": "BOM DIA", "en": "GOOD MORNING", "es": "BUENOS DÍAS",
        "fr": "BONJOUR", "de": "GUTEN MORGEN", "it": "BUONGIORNO", "zh": "早上好",
    },
    "boa tarde": {
        "pt": "BOA TARDE", "en": "GOOD AFTERNOON", "es": "BUENAS TARDES",
        "fr": "BON APRÈS-MIDI", "de": "GUTEN TAG", "it": "BUON POMERIGGIO", "zh": "下午好",
    },
    "boa noite": {
        "pt": "BOA NOITE", "en": "GOOD EVENING", "es": "BUENAS NOCHES",
        "fr": "BONSOIR", "de": "GUTEN ABEND", "it": "BUONASERA", "zh": "晚上好",
    },
    "obrigado": {
        "pt": "OBRIGADO", "en": "THANK YOU", "es": "GRACIAS",
        "fr": "MERCI", "de": "DANKE", "it": "GRAZIE", "zh": "谢谢",
    },
    "obrigada": {
        "pt": "OBRIGADA", "en": "THANK YOU", "es": "GRACIAS",
        "fr": "MERCI", "de": "DANKE", "it": "GRAZIE", "zh": "谢谢",
    },
    "atenção": {
        "pt": "ATENÇÃO", "en": "ATTENTION", "es": "ATENCIÓN",
        "fr": "ATTENTION", "de": "ACHTUNG", "it": "ATTENZIONE", "zh": "注意",
    },
    "atencao": {
        "pt": "ATENÇÃO", "en": "ATTENTION", "es": "ATENCIÓN",
        "fr": "ATTENTION", "de": "ACHTUNG", "it": "ATTENZIONE", "zh": "注意",
    },
    "aviso": {
        "pt": "AVISO", "en": "NOTICE", "es": "AVISO",
        "fr": "AVIS", "de": "HINWEIS", "it": "AVVISO", "zh": "提示",
    },
    "próximo hino": {
        "pt": "PRÓXIMO HINO", "en": "NEXT HYMN", "es": "PRÓXIMO HIMNO",
        "fr": "PROCHAIN CANTIQUE", "de": "NÄCHSTES LIED", "it": "PROSSIMO INNO", "zh": "下一首圣诗",
    },
    "proximo hino": {
        "pt": "PRÓXIMO HINO", "en": "NEXT HYMN", "es": "PRÓXIMO HIMNO",
        "fr": "PROCHAIN CANTIQUE", "de": "NÄCHSTES LIED", "it": "PROSSIMO INNO", "zh": "下一首圣诗",
    },
    "santa ceia": {
        "pt": "SANTA CEIA", "en": "HOLY COMMUNION", "es": "SANTA CENA",
        "fr": "SAINTE CÈNE", "de": "ABENDMAHL", "it": "SANTA CENA", "zh": "圣餐",
    },
    "batismo": {
        "pt": "BATISMO", "en": "BAPTISM", "es": "BAUTISMO",
        "fr": "BAPTÊME", "de": "TAUFE", "it": "BATTESIMO", "zh": "洗礼",
    },
}

_OFFLINE_WORDS = {
    "intervalo": {"en": "break", "es": "intervalo", "fr": "pause", "de": "pause", "it": "pausa", "zh": "休息", "pt": "intervalo"},
    "minutos": {"en": "minutes", "es": "minutos", "fr": "minutes", "de": "minuten", "it": "minuti", "zh": "分钟", "pt": "minutos"},
    "minuto": {"en": "minute", "es": "minuto", "fr": "minute", "de": "minute", "it": "minuto", "zh": "分钟", "pt": "minuto"},
    "horas": {"en": "hours", "es": "horas", "fr": "heures", "de": "stunden", "it": "ore", "zh": "小时", "pt": "horas"},
    "hora": {"en": "hour", "es": "hora", "fr": "heure", "de": "stunde", "it": "ora", "zh": "小时", "pt": "hora"},
    "segundo": {"en": "second", "es": "segundo", "fr": "seconde", "de": "sekunde", "it": "secondo", "zh": "秒", "pt": "segundo"},
    "segundos": {"en": "seconds", "es": "segundos", "fr": "secondes", "de": "sekunden", "it": "secondi", "zh": "秒", "pt": "segundos"},
    "tempo": {"en": "time", "es": "tiempo", "fr": "temps", "de": "zeit", "it": "tempo", "zh": "时间", "pt": "tempo"},
    "hoje": {"en": "today", "es": "hoy", "fr": "aujourd'hui", "de": "heute", "it": "oggi", "zh": "今天", "pt": "hoje"},
    "amanhã": {"en": "tomorrow", "es": "mañana", "fr": "demain", "de": "morgen", "it": "domani", "zh": "明天", "pt": "amanhã"},
    "agora": {"en": "now", "es": "ahora", "fr": "maintenant", "de": "jetzt", "it": "ora", "zh": "现在", "pt": "agora"},
    "culto": {"en": "service", "es": "culto", "fr": "culte", "de": "gottesdienst", "it": "culto", "zh": "礼拜", "pt": "culto"},
    "oração": {"en": "prayer", "es": "oración", "fr": "prière", "de": "gebet", "it": "preghiera", "zh": "祷告", "pt": "oração"},
    "oracao": {"en": "prayer", "es": "oración", "fr": "prière", "de": "gebet", "it": "preghiera", "zh": "祷告", "pt": "oracao"},
    "louvor": {"en": "praise", "es": "alabanza", "fr": "louange", "de": "lobpreis", "it": "lode", "zh": "赞美", "pt": "louvor"},
    "mensagem": {"en": "message", "es": "mensaje", "fr": "message", "de": "botschaft", "it": "messaggio", "zh": "信息", "pt": "mensagem"},
    "pregação": {"en": "sermon", "es": "predicación", "fr": "prédication", "de": "predigt", "it": "predica", "zh": "讲道", "pt": "pregação"},
    "pregacao": {"en": "sermon", "es": "predicación", "fr": "prédication", "de": "predigt", "it": "predica", "zh": "讲道", "pt": "pregacao"},
    "oferta": {"en": "offering", "es": "ofrenda", "fr": "offrande", "de": "opfergabe", "it": "offerta", "zh": "奉献", "pt": "oferta"},
    "dízimo": {"en": "tithe", "es": "diezmo", "fr": "dîme", "de": "zehnte", "it": "decima", "zh": "十一奉献", "pt": "dízimo"},
    "dizimo": {"en": "tithe", "es": "diezmo", "fr": "dîme", "de": "zehnte", "it": "decima", "zh": "十一奉献", "pt": "dizimo"},
    "hino": {"en": "hymn", "es": "himno", "fr": "cantique", "de": "lied", "it": "inno", "zh": "圣诗", "pt": "hino"},
    "música": {"en": "music", "es": "música", "fr": "musique", "de": "musik", "it": "musica", "zh": "音乐", "pt": "música"},
    "musica": {"en": "music", "es": "música", "fr": "musique", "de": "musik", "it": "musica", "zh": "音乐", "pt": "musica"},
    "igreja": {"en": "church", "es": "iglesia", "fr": "église", "de": "kirche", "it": "chiesa", "zh": "教会", "pt": "igreja"},
    "pastor": {"en": "pastor", "es": "pastor", "fr": "pasteur", "de": "pfarrer", "it": "pastore", "zh": "牧师", "pt": "pastor"},
    "deus": {"en": "god", "es": "dios", "fr": "dieu", "de": "gott", "it": "dio", "zh": "神", "pt": "deus"},
    "jesus": {"en": "jesus", "es": "jesús", "fr": "jésus", "de": "jesus", "it": "gesù", "zh": "耶稣", "pt": "jesus"},
    "bíblia": {"en": "bible", "es": "biblia", "fr": "bible", "de": "bibel", "it": "bibbia", "zh": "圣经", "pt": "bíblia"},
    "biblia": {"en": "bible", "es": "biblia", "fr": "bible", "de": "bibel", "it": "bibbia", "zh": "圣经", "pt": "biblia"},
    "batismo": {"en": "baptism", "es": "bautismo", "fr": "baptême", "de": "taufe", "it": "battesimo", "zh": "洗礼", "pt": "batismo"},
    "comunhão": {"en": "communion", "es": "comunión", "fr": "communion", "de": "gemeinschaft", "it": "comunione", "zh": "圣餐", "pt": "comunhão"},
    "comunhao": {"en": "communion", "es": "comunión", "fr": "communion", "de": "gemeinschaft", "it": "comunione", "zh": "圣餐", "pt": "comunhao"},
    "bem-vindos": {"en": "welcome", "es": "bienvenidos", "fr": "bienvenue", "de": "willkommen", "it": "benvenuti", "zh": "欢迎", "pt": "bem-vindos"},
    "bem-vindo": {"en": "welcome", "es": "bienvenido", "fr": "bienvenue", "de": "willkommen", "it": "benvenuto", "zh": "欢迎", "pt": "bem-vindo"},
    "obrigado": {"en": "thank you", "es": "gracias", "fr": "merci", "de": "danke", "it": "grazie", "zh": "谢谢", "pt": "obrigado"},
    "obrigada": {"en": "thank you", "es": "gracias", "fr": "merci", "de": "danke", "it": "grazie", "zh": "谢谢", "pt": "obrigada"},
    "aguarde": {"en": "wait", "es": "espere", "fr": "attendez", "de": "warten", "it": "attendi", "zh": "等待", "pt": "aguarde"},
    "atenção": {"en": "attention", "es": "atención", "fr": "attention", "de": "achtung", "it": "attenzione", "zh": "注意", "pt": "atenção"},
    "atencao": {"en": "attention", "es": "atención", "fr": "attention", "de": "achtung", "it": "attenzione", "zh": "注意", "pt": "atencao"},
    "silêncio": {"en": "silence", "es": "silencio", "fr": "silence", "de": "stille", "it": "silenzio", "zh": "安静", "pt": "silêncio"},
    "silencio": {"en": "silence", "es": "silencio", "fr": "silence", "de": "stille", "it": "silenzio", "zh": "安静", "pt": "silencio"},
    "aviso": {"en": "notice", "es": "aviso", "fr": "avis", "de": "hinweis", "it": "avviso", "zh": "提示", "pt": "aviso"},
    "bom": {"en": "good", "es": "buen", "fr": "bon", "de": "gut", "it": "buon", "zh": "好", "pt": "bom"},
    "boa": {"en": "good", "es": "buena", "fr": "bonne", "de": "gute", "it": "buona", "zh": "好", "pt": "boa"},
    "dia": {"en": "day", "es": "día", "fr": "jour", "de": "tag", "it": "giorno", "zh": "天", "pt": "dia"},
    "tarde": {"en": "afternoon", "es": "tarde", "fr": "après-midi", "de": "nachmittag", "it": "pomeriggio", "zh": "下午", "pt": "tarde"},
    "noite": {"en": "night", "es": "noche", "fr": "nuit", "de": "nacht", "it": "notte", "zh": "夜", "pt": "noite"},
    "manhã": {"en": "morning", "es": "mañana", "fr": "matin", "de": "morgen", "it": "mattina", "zh": "早上", "pt": "manhã"},
    "manha": {"en": "morning", "es": "mañana", "fr": "matin", "de": "morgen", "it": "mattina", "zh": "早上", "pt": "manha"},
    "próximo": {"en": "next", "es": "próximo", "fr": "prochain", "de": "nächste", "it": "prossimo", "zh": "下一个", "pt": "próximo"},
    "proximo": {"en": "next", "es": "próximo", "fr": "prochain", "de": "nächste", "it": "prossimo", "zh": "下一个", "pt": "proximo"},
    "anterior": {"en": "previous", "es": "anterior", "fr": "précédent", "de": "vorherige", "it": "precedente", "zh": "上一个", "pt": "anterior"},
    "início": {"en": "start", "es": "inicio", "fr": "début", "de": "anfang", "it": "inizio", "zh": "开始", "pt": "início"},
    "inicio": {"en": "start", "es": "inicio", "fr": "début", "de": "anfang", "it": "inizio", "zh": "开始", "pt": "inicio"},
    "fim": {"en": "end", "es": "fin", "fr": "fin", "de": "ende", "it": "fine", "zh": "结束", "pt": "fim"},
    "pausa": {"en": "pause", "es": "pausa", "fr": "pause", "de": "pause", "it": "pausa", "zh": "暂停", "pt": "pausa"},
    "continuar": {"en": "continue", "es": "continuar", "fr": "continuer", "de": "fortsetzen", "it": "continua", "zh": "继续", "pt": "continuar"},
    "parar": {"en": "stop", "es": "parar", "fr": "arrêter", "de": "stoppen", "it": "fermare", "zh": "停止", "pt": "parar"},
    "sim": {"en": "yes", "es": "sí", "fr": "oui", "de": "ja", "it": "sì", "zh": "是", "pt": "sim"},
    "não": {"en": "no", "es": "no", "fr": "non", "de": "nein", "it": "no", "zh": "不", "pt": "não"},
    "nao": {"en": "no", "es": "no", "fr": "non", "de": "nein", "it": "no", "zh": "不", "pt": "nao"},
    "todos": {"en": "all", "es": "todos", "fr": "tous", "de": "alle", "it": "tutti", "zh": "所有", "pt": "todos"},
    "irmão": {"en": "brother", "es": "hermano", "fr": "frère", "de": "bruder", "it": "fratello", "zh": "兄弟", "pt": "irmão"},
    "irmao": {"en": "brother", "es": "hermano", "fr": "frère", "de": "bruder", "it": "fratello", "zh": "兄弟", "pt": "irmao"},
    "irmã": {"en": "sister", "es": "hermana", "fr": "sœur", "de": "schwester", "it": "sorella", "zh": "姐妹", "pt": "irmã"},
    "irma": {"en": "sister", "es": "hermana", "fr": "sœur", "de": "schwester", "it": "sorella", "zh": "姐妹", "pt": "irma"},
    "família": {"en": "family", "es": "familia", "fr": "famille", "de": "familie", "it": "famiglia", "zh": "家庭", "pt": "família"},
    "familia": {"en": "family", "es": "familia", "fr": "famille", "de": "familie", "it": "famiglia", "zh": "家庭", "pt": "familia"},
    "crianças": {"en": "children", "es": "niños", "fr": "enfants", "de": "kinder", "it": "bambini", "zh": "儿童", "pt": "crianças"},
    "criancas": {"en": "children", "es": "niños", "fr": "enfants", "de": "kinder", "it": "bambini", "zh": "儿童", "pt": "criancas"},
    "jovens": {"en": "youth", "es": "jóvenes", "fr": "jeunes", "de": "jugendliche", "it": "giovani", "zh": "青年", "pt": "jovens"},
    "telão": {"en": "screen", "es": "pantalla", "fr": "écran", "de": "leinwand", "it": "schermo", "zh": "大屏", "pt": "telão"},
    "telao": {"en": "screen", "es": "pantalla", "fr": "écran", "de": "leinwand", "it": "schermo", "zh": "大屏", "pt": "telao"},
    "câmera": {"en": "camera", "es": "cámara", "fr": "caméra", "de": "kamera", "it": "camera", "zh": "相机", "pt": "câmera"},
    "camera": {"en": "camera", "es": "cámara", "fr": "caméra", "de": "kamera", "it": "camera", "zh": "相机", "pt": "camera"},
    "vídeo": {"en": "video", "es": "vídeo", "fr": "vidéo", "de": "video", "it": "video", "zh": "视频", "pt": "vídeo"},
    "video": {"en": "video", "es": "vídeo", "fr": "vidéo", "de": "video", "it": "video", "zh": "视频", "pt": "video"},
    "imagem": {"en": "image", "es": "imagen", "fr": "image", "de": "bild", "it": "immagine", "zh": "图像", "pt": "imagem"},
    "salvar": {"en": "save", "es": "guardar", "fr": "enregistrer", "de": "speichern", "it": "salva", "zh": "保存", "pt": "salvar"},
    "carregar": {"en": "load", "es": "cargar", "fr": "charger", "de": "laden", "it": "carica", "zh": "加载", "pt": "carregar"},
    "apagar": {"en": "delete", "es": "borrar", "fr": "effacer", "de": "löschen", "it": "cancella", "zh": "删除", "pt": "apagar"},
    "esgotado": {"en": "expired", "es": "agotado", "fr": "écoulé", "de": "abgelaufen", "it": "scaduto", "zh": "用尽", "pt": "esgotado"},
    "cronômetro": {"en": "timer", "es": "cronómetro", "fr": "chronomètre", "de": "stoppuhr", "it": "cronometro", "zh": "计时器", "pt": "cronômetro"},
    "cronometro": {"en": "timer", "es": "cronómetro", "fr": "chronomètre", "de": "stoppuhr", "it": "cronometro", "zh": "计时器", "pt": "cronometro"},
    "relógio": {"en": "clock", "es": "reloj", "fr": "horloge", "de": "uhr", "it": "orologio", "zh": "时钟", "pt": "relógio"},
    "relogio": {"en": "clock", "es": "reloj", "fr": "horloge", "de": "uhr", "it": "orologio", "zh": "时钟", "pt": "relogio"},
    "paz": {"en": "peace", "es": "paz", "fr": "paix", "de": "frieden", "it": "pace", "zh": "和平", "pt": "paz"},
    "amor": {"en": "love", "es": "amor", "fr": "amour", "de": "liebe", "it": "amore", "zh": "爱", "pt": "amor"},
    "fé": {"en": "faith", "es": "fe", "fr": "foi", "de": "glaube", "it": "fede", "zh": "信仰", "pt": "fé"},
    "fe": {"en": "faith", "es": "fe", "fr": "foi", "de": "glaube", "it": "fede", "zh": "信仰", "pt": "fe"},
    "esperança": {"en": "hope", "es": "esperanza", "fr": "espoir", "de": "hoffnung", "it": "speranza", "zh": "希望", "pt": "esperança"},
    "esperanca": {"en": "hope", "es": "esperanza", "fr": "espoir", "de": "hoffnung", "it": "speranza", "zh": "希望", "pt": "esperanca"},
    "graça": {"en": "grace", "es": "gracia", "fr": "grâce", "de": "gnade", "it": "grazia", "zh": "恩典", "pt": "graça"},
    "graca": {"en": "grace", "es": "gracia", "fr": "grâce", "de": "gnade", "it": "grazia", "zh": "恩典", "pt": "graca"},
    "amém": {"en": "amen", "es": "amén", "fr": "amen", "de": "amen", "it": "amen", "zh": "阿们", "pt": "amém"},
    "amem": {"en": "amen", "es": "amén", "fr": "amen", "de": "amen", "it": "amen", "zh": "阿们", "pt": "amem"},
    "glória": {"en": "glory", "es": "gloria", "fr": "gloire", "de": "herrlichkeit", "it": "gloria", "zh": "荣耀", "pt": "glória"},
    "gloria": {"en": "glory", "es": "gloria", "fr": "gloire", "de": "herrlichkeit", "it": "gloria", "zh": "荣耀", "pt": "gloria"},
    "aleluia": {"en": "hallelujah", "es": "aleluya", "fr": "alléluia", "de": "halleluja", "it": "alleluia", "zh": "哈利路亚", "pt": "aleluia"},
    "senhor": {"en": "lord", "es": "señor", "fr": "seigneur", "de": "herr", "it": "signore", "zh": "主", "pt": "senhor"},
    "evento": {"en": "event", "es": "evento", "fr": "événement", "de": "veranstaltung", "it": "evento", "zh": "活动", "pt": "evento"},
    "programa": {"en": "program", "es": "programa", "fr": "programme", "de": "programm", "it": "programma", "zh": "节目", "pt": "programa"},
    "feliz": {"en": "happy", "es": "feliz", "fr": "heureux", "de": "glücklich", "it": "felice", "zh": "快乐", "pt": "feliz"},
    "natal": {"en": "christmas", "es": "navidad", "fr": "noël", "de": "weihnachten", "it": "natale", "zh": "圣诞", "pt": "natal"},
    "com": {"en": "with", "es": "con", "fr": "avec", "de": "mit", "it": "con", "zh": "与", "pt": "com"},
    "sem": {"en": "without", "es": "sin", "fr": "sans", "de": "ohne", "it": "senza", "zh": "没有", "pt": "sem"},
    "para": {"en": "for", "es": "para", "fr": "pour", "de": "für", "it": "per", "zh": "为", "pt": "para"},
}


def _build_reverse_lexicon():
    """Índice reverso: palavra/frase em qualquer idioma → mapa de traduções."""
    rev = {}
    for entry in list(_OFFLINE_WORDS.values()) + list(_OFFLINE_PHRASES.values()):
        if not isinstance(entry, dict):
            continue
        for word in entry.values():
            if word:
                rev.setdefault(str(word).lower(), entry)
    return rev


_REVERSE_LEX = None


def _lexicon():
    global _REVERSE_LEX
    if _REVERSE_LEX is None:
        try:
            _REVERSE_LEX = _build_reverse_lexicon()
        except Exception:
            _REVERSE_LEX = {}
    return _REVERSE_LEX


def _offline_translate(text, src_lang, dst_lang):
    """Tradução offline instantânea (frases + léxico)."""
    raw = (text or "").strip()
    if not raw:
        return ""
    src_lang = str(src_lang or "pt")
    dst_lang = str(dst_lang or "en")
    if src_lang == dst_lang:
        return raw
    key = " ".join(raw.lower().split())
    entry = _OFFLINE_PHRASES.get(key)
    if entry and dst_lang in entry:
        out = entry[dst_lang]
        return out.upper() if raw.isupper() else out
    lex = _lexicon()
    hit = lex.get(key)
    if hit and dst_lang in hit:
        out = hit[dst_lang]
        return out.upper() if raw.isupper() else out
    import re as _re
    parts = _re.findall(r"\w+|[^\w\s]+|\s+", raw, flags=_re.UNICODE)
    out_parts = []
    changed = False
    for part in parts:
        if not part.strip() or part.isdigit() or not any(c.isalpha() for c in part):
            out_parts.append(part)
            continue
        lk = part.lower()
        wmap = _OFFLINE_WORDS.get(lk) or lex.get(lk)
        if isinstance(wmap, dict) and dst_lang in wmap:
            w = wmap[dst_lang]
            if part.isupper():
                w = w.upper()
            elif part[0].isupper():
                w = w[:1].upper() + w[1:]
            out_parts.append(w)
            changed = True
        else:
            out_parts.append(part)
    if not changed:
        return None
    return "".join(out_parts)


def translate_text(text, src_lang, dst_lang, prefer_offline=True, online=True):
    """Traduz texto: offline primeiro (rápido). Online só se online=True (usar em thread)."""
    text = (text or "").strip()
    if not text:
        return ""
    src_lang = str(src_lang or "pt")
    dst_lang = str(dst_lang or "en")
    if src_lang == dst_lang:
        return text

    def _ok(out):
        out = (out or "").strip()
        return out if out else None

    # --- OFFLINE (sempre, instantâneo, não trava) ---
    try:
        off = _offline_translate(text, src_lang, dst_lang)
        if _ok(off):
            return off
    except Exception as e:
        print("[translate offline]", e)

    # Argos Translate (local) — pode ser pesado; só se online permitido
    if online:
        try:
            import argostranslate.package
            import argostranslate.translate
            s = _LANG_GT.get(src_lang, src_lang)
            d = _LANG_GT.get(dst_lang, dst_lang)
            if s.startswith("zh"):
                s = "zh"
            if d.startswith("zh"):
                d = "zh"
            out = _ok(argostranslate.translate.translate(text, s, d))
            if out:
                return out
        except Exception:
            pass

    if prefer_offline and not online:
        return text  # não bloqueia UI com rede

    s = _LANG_GT.get(src_lang, src_lang)
    d = _LANG_GT.get(dst_lang, dst_lang)

    # --- ONLINE reforço ---
    try:
        from deep_translator import GoogleTranslator
        out = _ok(GoogleTranslator(source=s, target=d).translate(text))
        if out:
            return out
    except Exception:
        pass

    try:
        import json
        import urllib.parse
        import urllib.request
        for sl in (s, "auto"):
            q = urllib.parse.quote(text)
            url = (
                "https://translate.googleapis.com/translate_a/single"
                f"?client=gtx&sl={sl}&tl={d}&dt=t&q={q}"
            )
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                    )
                },
            )
            with urllib.request.urlopen(req, timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            parts = []
            try:
                for block in data[0] or []:
                    if block and block[0]:
                        parts.append(block[0])
            except Exception:
                pass
            out = _ok("".join(parts))
            if out:
                return out
    except Exception as e:
        print("[translate gtx]", e)

    try:
        import json
        import urllib.parse
        import urllib.request
        langpair = f"{s}|{d}"
        url = (
            "https://api.mymemory.translated.net/get?"
            + urllib.parse.urlencode({"q": text, "langpair": langpair})
        )
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        out = _ok((data.get("responseData") or {}).get("translatedText"))
        if out and not out.startswith("MYMEMORY WARNING"):
            return out
    except Exception as e:
        print("[translate mymemory]", e)

    return text


def find_app_logo():
    """Procura o logo ao lado do .py, no Desktop, Documents, etc."""
    from pathlib import Path as _P
    names = (
        "a_media_presenter_logo.png",
        "a_media_presenter_logo.jpg",
        "A_Media_Presenter_logo.png",
        "logo.png",
        "logo.jpg",
    )
    candidates = []
    try:
        if getattr(sys, "frozen", False):
            candidates.append(_P(sys.executable).resolve().parent)
            meipass = getattr(sys, "_MEIPASS", None)
            if meipass:
                candidates.append(_P(meipass))
        else:
            candidates.append(_P(__file__).resolve().parent)
    except Exception:
        pass
    try:
        candidates.append(_P.cwd())
    except Exception:
        pass
    try:
        home = _P.home()
        candidates += [
            home / "Desktop",
            home / "Desktop" / "TESTE 1 fusão",
            home / "OneDrive" / "Desktop",
            home / "Documents",
            home / "Documents" / "A_Media_Presenter",
            home / "Downloads",
        ]
    except Exception:
        pass
    for extra in (
        _P("/home/workdir/artifacts"),
        _P("/home/workdir/attachments"),
    ):
        candidates.append(extra)

    seen = set()
    found = None
    for folder in candidates:
        try:
            key = str(folder.resolve())
        except Exception:
            key = str(folder)
        if key in seen or not folder:
            continue
        seen.add(key)
        for name in names:
            try:
                fp = folder / name
                if fp.is_file() and fp.stat().st_size > 100:
                    found = fp
                    break
            except Exception:
                continue
        if found:
            break
        # um nível abaixo (pastas no Desktop)
        try:
            if folder.is_dir():
                for sub in folder.iterdir():
                    if not sub.is_dir():
                        continue
                    for name in names:
                        try:
                            fp = sub / name
                            if fp.is_file() and fp.stat().st_size > 100:
                                found = fp
                                break
                        except Exception:
                            continue
                    if found:
                        break
        except Exception:
            pass
        if found:
            break

    if found is None:
        return None

    # Copia para a pasta do .py para próximas execuções
    try:
        dest_dir = _P(__file__).resolve().parent
        dest = dest_dir / "a_media_presenter_logo.png"
        if not dest.is_file() or dest.resolve() != found.resolve():
            import shutil
            shutil.copy2(str(found), str(dest))
            return dest
    except Exception:
        pass
    return found



from pathlib import Path

from PySide6.QtCore import (
    Qt, QTimer, QRect, QRectF, QSize, QUrl, QPoint, QEvent,
    QPropertyAnimation, QEasingCurve, QObject, QThread, Signal, Slot,
)
from PySide6.QtGui import (
    QFont, QColor, QPainter, QGuiApplication, QKeySequence, QShortcut,
    QFontMetrics, QPen, QPixmap, QIcon, QImage, QImageReader, QBrush,
    QPainterPath, QMovie, QPolygon, QTransform,
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QSpinBox, QComboBox, QCheckBox, QFrame, QColorDialog,
    QSizePolicy, QMessageBox, QDialog, QScrollArea, QSplitter, QFileDialog, QSlider, QTextEdit,
    QProgressBar, QMenu,
)
# v1.8.0: motor GPU do Monitor B (OpenGL 3.3, texturas YUV + shader).
# Import opcional: sem QtOpenGL o programa segue 100% no motor CPU.
try:
    from PySide6.QtOpenGLWidgets import QOpenGLWidget
    from PySide6.QtOpenGL import (
        QOpenGLShader, QOpenGLShaderProgram, QOpenGLTexture,
        QOpenGLPixelTransferOptions, QOpenGLVertexArrayObject,
    )
    from PySide6.QtGui import QSurfaceFormat, QMatrix3x3
    GPU_WIDGET_OK = True
except Exception:
    QOpenGLWidget = QWidget
    QOpenGLShader = QOpenGLShaderProgram = QOpenGLTexture = None
    QOpenGLPixelTransferOptions = QSurfaceFormat = QMatrix3x3 = None
    QOpenGLVertexArrayObject = None
    GPU_WIDGET_OK = False

try:
    from PySide6.QtMultimedia import (
        QMediaDevices, QCamera, QMediaCaptureSession, QVideoSink, QVideoFrame,
        QMediaPlayer, QAudioOutput, QAudioInput, QVideoFrameFormat,
    )
    QT_CAMERA_OK = True
    QT_PLAYER_OK = True
    QT_AUDIO_IN_OK = True
except Exception:
    QAudioInput = None
    QT_AUDIO_IN_OK = False
    try:
        from PySide6.QtMultimedia import (
            QMediaDevices, QCamera, QMediaCaptureSession, QVideoSink, QVideoFrame,
            QMediaPlayer, QAudioOutput, QVideoFrameFormat,
        )
        QT_CAMERA_OK = True
        QT_PLAYER_OK = True
    except Exception:
        try:
            from PySide6.QtMultimedia import (
                QMediaDevices, QCamera, QMediaCaptureSession, QVideoSink, QVideoFrame,
                QVideoFrameFormat,
            )
            QT_CAMERA_OK = True
            QMediaPlayer = None
            QAudioOutput = None
            QVideoFrameFormat = None
            QT_PLAYER_OK = False
        except Exception:
            QMediaDevices = QCamera = QMediaCaptureSession = QVideoSink = QVideoFrame = None
            QMediaPlayer = QAudioOutput = QVideoFrameFormat = None
            QT_CAMERA_OK = False
            QT_PLAYER_OK = False

# Canvas lógico fixo: entrada e saída em 1920×1080 (16:9)
CANVAS_W, CANVAS_H = 1920, 1080
# v1.6.0: MOTOR dedicado do mosaico de 2 vídeos (thread própria):
# conversão/escala/composição fora da thread da interface, ritmo fixo
# ~30 fps com descarte de frame atrasado. Ver classe _MosaicEngine.
# v1.6.1: mosaico com 3 ESPAÇOS verticais — Vídeo 1 | Vídeo 2 |
# foto/fundo+texto dinâmico. Canvas interno 1278x720 (3 faixas iguais
# de 426x720; praticamente os mesmos pixels dos 1280x720 da v1.6.0,
# sem voltar ao peso da v1.5.1). O 3º espaço é um tile estático
# cacheado (renderizado 1x por mudança, nunca por frame).
MOSAIC_LANES = 2                    # faixas de VÍDEO
MOSAIC_SPACES = 3                   # 2 vídeos + foto/fundo/texto
MOSAIC_CANVAS_W, MOSAIC_CANVAS_H = 1278, 720
MOSAIC_LANE_W = MOSAIC_CANVAS_W // MOSAIC_SPACES   # 426
MOSAIC_FRAME_MIN_DT = 0.031      # teto ~33 fps: fonte 30 fps passa inteira
MOSAIC_ENGINE_DT_MS = 33         # rede de segurança; o motor acorda no frame
MOSAIC_REPAINT_DT_MS = 16        # redesenho coalescido (sem esperar 33 ms)
# v1.6.4: teto de fps do mosaico por PIXELS TOTAIS da fonte (não só
# pelo maior lado): vídeo vertical de celular 1080x1920 tem os mesmos
# 2,07 Mpx de um 1920x1080 e 1440x2560 tem 3,69 Mpx — o limite antigo
# por maior lado deixava o vertical pesado passar como se fosse leve.
# (pixels máximos, intervalo mínimo entre frames aceitos, pesado?)
# v1.7.3: tetos alinhados à cadência real das fontes. O teto antigo
# de 25 fps p/ 1080p descartava 1 a cada 6 frames de um vídeo de
# 30 fps (micro-engasgo ritmado); a conversão por planos medida
# (~2 ms/faixa) sustenta 30 fps nas duas faixas. Aceite por agenda
# com tolerância (ver _cadence_accept), sem punir jitter de chegada.
MOSAIC_FRAME_TIERS = (
    (1_000_000, 0.031, False),   # até ~720p (horiz. ou vert.): 30 fps
    (2_200_000, 0.031, False),   # 1080p / 1080x1920: 30 fps inteiros
    (4_000_000, 0.040, True),    # 1440p / 1440x2560: ~25 fps + aviso
    (9_000_000, 0.050, True),    # 4K / 2160x3840: ~20 fps + aviso
)
MOSAIC_FRAME_TIER_MAX = (0.066, True)   # acima de 4K: ~15 fps + aviso
# v1.6.2: motor de frames da captura (fundo + vídeo sobre/fila)
# v1.7.3: teto da captura 1280x720 (era 1600x900: converter câmera
# 1080p p/ 1600x900 media ~8-14 ms/frame no motor; p/ 1280x720,
# ~5 ms — e o composto vivo também é 1280x720, telão amplia 1x).
CAP_FRAME_MAX_W = 1280           # teto da imagem entregue à cena
CAP_FRAME_HEAVY_MAX_W = 1024     # fonte >1080p: teto menor
CAP_FRAME_MIN_DT = 0.031         # 30 fps inteiros (pula, não enfileira)
# v1.7.0/v1.7.1: fundos abstratos animados do Monitor C
# (procedurais, fundo preto, atrás da escrita). 12 padrões coloridos; o ciclo visual de
# cada um é longo (equivalente a loop de 3-4 min) e o frame é
# gerado a ~15 fps em 960x540 só com o fundo ligado.
BG_C_PATTERNS = (
    ("ondas", "1 · Ondas coloridas"),
    ("particulas", "2 · Partículas / estrelas coloridas"),
    ("grade", "3 · Grade neon em perspectiva"),
    ("circulos", "4 · Círculos concêntricos coloridos"),
    ("aurora", "5 · Aurora colorida / faixas"),
    ("linhas", "6 · Linhas geométricas coloridas"),
    ("pontos", "7 · Chuva de pontos coloridos"),
    ("espiral", "8 · Espiral colorida"),
    ("triangulos", "9 · Triângulos flutuantes"),
    ("bolhas", "10 · Bolhas coloridas subindo"),
    ("diagonais", "11 · Faixas diagonais neon"),
    ("caleidoscopio", "12 · Caleidoscópio"),
)
BG_C_FRAME_W, BG_C_FRAME_H = 960, 540
BG_C_DT_MS = 66                  # ~15 fps, só com o fundo ligado

# Versão do app (exibida no título da janela) — v1.1.0: log de erros em
# arquivo e configurações da janela salvas em JSON (settings.json).
# v1.2.0: abertura no macOS em janela (~50% da tela, lado a lado 50/50)
# para os painéis não cortarem; geometria restaurada limitada à tela.
# v1.2.1: pasta de dados do usuário no Linux quando instalado via .deb
# (executável em /usr/bin não é gravável).
# v1.3.0: controle remoto pelo iPhone — o app serve uma página de controle
# na rede local (Wi-Fi) em http://<IP-do-PC>:8765 para iniciar/pausar,
# zerar, ajustar o tempo, blackout e o modo regressiva/progressiva.
# v1.3.1: layout responsivo no Mac — janela de 50% de verdade, dígitos e
# fileiras de controles se ajustam à largura do painel (sem cortar nem
# sobrepor controles e monitores); migração única da geometria antiga.
# v1.3.8: saída externa no Mac sem apagar o painel — nada de fullscreen
# nativo do macOS (Space próprio apaga a outra tela) nem saída padrão na
# tela do painel; roteamento validado e diagnóstico na barra de status.
# v1.4.1: remoto universal (qualquer celular/navegador, ES5/XHR, sem
# tela preta) + logo maior. v1.3.9: controle remoto refeito (QR code no
# topo, aviso ao telão pelo celular, tempo personalizado, esgotado com
# excedente) — ainda não entregue, entra junto na v1.4.0.
# v1.4.0: clique (sem arrastar) num monitor PVW A/B/C rola a coluna de
# controles até a seção correspondente, alinhada no topo e destacada.
# v1.4.2: remoto do celular ganha aparência — cor de fundo/número/aviso,
# tamanho das fontes (número e aviso) e idioma da escrita do aviso,
# ligados aos controles reais do programa.
# v1.4.3: FECHAR SAÍDAS fecha TODAS as saídas — faltava a captura
# (capture_outputs), que ficava aberta no telão após o clique.
# v1.5.0: MOSAICO de 3 vídeos no Monitor B (ferramenta nova, adicional
# e independente: 3 faixas verticais lado a lado na cena 1920x1080,
# controles próprios; desligado, o Monitor B é exatamente o de antes)
# + barrinha roxa de ROTEAMENTO subida ao topo da coluna de controles.
# v1.5.1: mosaico leve (sem travar ao inserir 3 vídeos: frames limitados
# a 640x720/~25fps por faixa, composição coalescida a ~25fps sem
# suavização cara, carga do mosaico contada, abertura escalonada sem
# bloquear a interface, câmera pausada enquanto o mosaico está ligado)
# e áudio do mosaico nasce MUTADO (Alan sobe o som manualmente).
# v1.6.0: mosaico de SOMENTE 2 vídeos com MOTOR dedicado (thread
# própria de conversão/composição 1280x720, mailbox sem fila, teto de
# fps por peso da fonte, aviso de vídeo pesado) — Alan relatou que a
# v1.5.1 ainda travava/ficava pesada no Windows. Áudio segue nascendo
# mutado; o resto do programa intacto.
# v1.6.1: mosaico com 3 espaços — Vídeo 1 | Vídeo 2 | foto/imagem ou
# fundo (cor) com TEXTO dinâmico por cima (escreve e muda na hora,
# cor/tamanho/alinhamento ajustáveis). O 3º espaço é tile estático
# cacheado entregue ao motor (render 1x por mudança, zero por frame);
# canvas interno 1278x720 (3 faixas de 426px). Sem travar: os 2
# vídeos seguem no motor dedicado e o áudio nasce mutado.
# v1.6.2: botão "+ Vídeos" (fila/vídeo sobre) sem travar — Alan
# relatou vídeo travando e demorando para carregar. Causas: a
# duração de TODOS os vídeos da fila era sondada na thread da
# interface (ffprobe síncrono / QEventLoop de até 1,2 s por arquivo,
# competindo com o player que estava abrindo o mesmo arquivo) e a
# conversão de cada frame (toImage em resolução cheia + escala
# suave até 1920px a ~45 fps) rodava na GUI, somada à composição
# 1920x1080 com suavização a até ~60x/s. Agora: duração sondada de
# forma assíncrona e escalonada (1 por vez, sem bloquear), frames
# da captura convertidos no motor _CapFrameEngine (thread própria,
# mailbox sem fila, teto de fps/resolução por peso da fonte, aviso
# de vídeo pesado), primeiro frame aguardado de verdade (sem pausa
# aos 40 ms antes do frame chegar) com "carregando…" imediato na
# fila, e composição sem suavização a ~30x/s com vídeo tocando.
# v1.6.3: botão independente de DESLIGAR cada tela, debaixo de cada
# botão "→ Telão" (só cronômetro, só relógio, juntos, captura e dia
# da semana) — pedido do Alan: amarelo claro normal, VERMELHO quando
# acionado. Desliga só aquela saída (não para cronômetro/vídeos/
# mosaico, não fecha o painel, não mexe nas outras telas) e acionar
# de novo religa no mesmo roteamento. ABRIR SAÍDAS religa todas;
# FECHAR SAÍDAS fecha todas e volta os botões ao amarelo.
# v1.6.4: VÍDEO VERTICAL no mosaico sem travar — Alan testou a
# v1.6.3: "os videos quando inseridos na vertical estão travando
# como antes". Causa medida: cada frame era convertido INTEIRO
# (toImage YUV->RGB de 1080x1920 = 2,07 Mpx, ~7 ms só de conversão
# na VM; vídeo de celular guardado deitado com rotação nos
# metadados ainda era GIRADO em resolução cheia dentro do
# toImage) para aproveitar só a faixa de 426x720, e o teto de fps
# pelo maior lado tratava 1080x1920/1440x2560 como fonte leve.
# Agora o motor reduz os PLANOS YUV direto para o tamanho da
# faixa (rotação aplicada nessa escala barata) e só converte
# YUV->RGB nos 426x720 finais (~3 ms/frame medido, independente
# da resolução da fonte; 2160x3840: ~90 ms -> ~3,5 ms), com teto
# de fps por pixels totais e aviso de vídeo pesado. Formato sem
# caminho por planos cai no caminho antigo (toImage), sem quebrar.
# Qualquer vídeo/resolução/formato/orientação: o ajuste da faixa
# (teto de fps pelo peso) é definido na inserção e mantido, e a
# faixa exibida é sempre 426x720 — resolução estável, sem oscilar.
# Volume/mudo agora é INDEPENDENTE por vídeo (Som 1/Som 2 debaixo
# de cada um, nascendo mutado; trocar um vídeo remuta só ele).
# v1.7.0 (Windows, pedido do Alan 28/12/2026): (1) trio Telão/
# Desligar tela/Blackout alinhado em coluna à DIREITA em cada
# monitor (A: em cada linha de roteamento, blackout do A
# sincronizado; B e C: trio próprio), blackout individual de
# verdade por monitor (reprojetar não apaga mais o blackout de
# B/C) e barra superior servindo o Monitor A, com ABRIR/FECHAR
# SAÍDAS para o programa inteiro. (2) Mosaico do Monitor B com
# FILA individual por insert de vídeo (um só em loop ou vários
# em sequência+loop), troca de posição das 3 verticais (incl.
# foto), vertical de foto com várias fotos passando de 1 a 10 s
# ou uma estática, e desligar qualquer vertical (2 na tela ou 1
# em tela cheia) — motor/thread/mailbox/redução por planos/fps
# por pixels/áudio nascendo mutado mantidos, sem travar.
# (3) Monitor C com 7 fundos abstratos animados estilo Resolume
# (fundo preto, discretos atrás da escrita), gerados de forma
# PROCEDURAL no programa: equivalem a loops de 3-4 min sem
# pesar o .exe com 7 arquivos de vídeo.
# v1.7.1 (Windows): Alan testou a v1.7.0 e 2 vídeos na vertical
# não tocavam em sequência nem entravam em loop. Causa real:
# _mosaic_on_status fazia int(status) no enum MediaStatus do
# PySide6 (TypeError, engolido pelo except) — o EndOfMedia nunca
# avançava a fila. Corrigido (comparação de enum + rede de
# segurança por posição/duração) e nomes claros nos botões:
# "Somente um vídeo em loop" / "Dois/Vários vídeos em loop na
# sequência". Monitor C: 12 fundos mais coloridos, velocidade
# do movimento ajustável (padrão mais rápido) e botões de cor
# individual do dia, da data e do relógio.
# v1.7.2 (Windows): Alan testou a v1.7.1 — verticais fluem, mas
# sequência/loop ainda não repetia; câmera e vídeo da captura
# travando/lentos; dígitos do cronômetro do Monitor B
# espalhados; botões de cor do C não encontrados.
# Sequência: o loop NATIVO infinito (setLoops) do backend
# Windows nunca dispara EndOfMedia e a posição salta do fim
# para o início entre notificações, pulando o limiar da rede
# de segurança — agora NUNCA há loop nativo no mosaico
# (sempre Once) e um watchdog de 100 ms lê posição/duração/
# estado de cada vertical e avança/repete por conta própria
# (fim, posição no fim, posição que voltou = wrap, ou player
# parado no fim). Câmera: saiu da thread da interface
# (QueuedConnection + toImage cheio + cópia a cada frame) e
# entrou no motor da captura (slot 0, mailbox, redução por
# planos YUV, teto de fps); vídeo da captura idem (planos
# reduzidos direto, sem toImage em resolução cheia).
# Dígitos do B: mesmo tamanho/visual do principal, centrados.
# Cores do C: os 3 botões juntos e grandes logo no topo da
# seção (antes: dia na 1ª linha, data/relógio enterrados na
# linha 7 do grid, fora da vista).
# v1.7.3 (Windows): REVISÃO PROFUNDA da reprodução do Monitor B
# (Alan: tudo liso, sem micro-travamentos — mosaico, câmera,
# vídeo da captura e fila). Gargalos medidos: (1) motores só
# acordavam no timer de 33 ms — frame que chegava logo depois
# do tick esperava até 33 ms (jitter de apresentação); agora o
# submit ACORDA o motor na hora (sinal queued) e o timer é só
# rede de segurança. (2) Teto de 25 fps p/ fonte 1080p30
# descartava 1/6 dos frames (engasgo ritmado) e o aceite por
# "tempo desde o último" punia jitter de chegada; agora tetos
# alinhados (30 fps até 1080p) e aceite por AGENDA com
# tolerância de 4 ms. (3) Câmera/vídeo da captura convertiam
# p/ 1600x900 (~8-14 ms/frame) e a cena compunha 1920x1080 com
# suavização forçada na GUI a ~30x/s; agora frame da captura
# ≤1280x720, composto VIVO 1280x720 (estático segue 1920x1080),
# sem suavização em mídia ao vivo e PVW/telão só redesenham
# quando há frame novo (ou 2x/s p/ relógio/overlay). (4)
# Conversão por planos copiava linha a linha em Python quando
# o stride não casava (426px); agora o plano é desenhado já no
# stride do frame de saída e copiado de uma vez. (5) Câmera
# negociada ≤1920x1080 ~30 fps (antes: formato padrão do
# driver, que pode ser 4K/60 e saturar decodificação/conversão
# p/ depois descartar metade). Diagnóstico discreto de fps/
# descartes nos controles do Monitor B.
# v1.7.4 (Windows): PRODUÇÃO MÁXIMA no Monitor B (Alan: vários
# verticais carregados, frames retardados/picados). Medição da
# v1.7.3: cada vertical acordava o motor separadamente -> 60
# apresentações/s fora de fase (p50 16,7 ms) p/ fontes de 30 fps,
# e a GUI fazia composto escalado + texto de overlay + PVW +
# telão a cada uma. Agora: PACING sincronizado (as verticais
# apresentam JUNTAS no ritmo da fonte, ~30/s, deadline preciso,
# sem rajada de recuperação), composto do mosaico direto 1:1
# com overlay CACHEADO (texto só re-renderiza quando muda; sem
# overlay o canvas vai direto, zero cópia), PVW em meia taxa
# quando o telão está aberto (telão tem prioridade), buffers de
# conversão reutilizados, threads dos motores em prioridade
# alta e MODO PRODUÇÃO ADAPTATIVO automático: se o p95 de
# apresentação ou o custo da GUI estourarem, o canvas interno
# cai p/ 75% e depois 50% (fluidez primeiro, como pedido) e
# volta sozinho quando folgar. Diagnóstico mostra fps, p95,
# descartes e o nível do modo produção.
# v1.8.0 (Windows): MOTOR GPU do Monitor B, estilo vMix/OBS.
# Alan: fluidez ainda picotada em produção máxima e resolução
# degradada pelo adaptativo. Agora PVW e telão são superfícies
# OpenGL 3.3: os planos YUV do QVideoSink (NV12/YUV420P/422P/
# P010/10-bit/YUYV/UYVY/RGB) viram texturas e o shader faz
# conversão de cor, crop/fit, rotação de celular, formas e a
# composição das camadas — sem conversão YUV->RGB, sem escala
# nem composto QImage na CPU, e sem queda adaptativa de
# resolução. Escala com a placa (Iris Xe integrada ou RTX
# dedicada, mesmo motor). O motor CPU atual continua inteiro
# como RESERVA AUTOMÁTICA: se o contexto/shader falhar, se não
# apresentar frames ou se a leitura de luminância mostrar
# preto com fonte clara, volta sozinho ao caminho anterior e
# avisa no diagnóstico (motor GPU/CPU, fps e p95). Desligável
# na caixa "Motor GPU" e por A_MEDIA_GPU=0.
# v1.8.1 (Mac): mesma v1.8.0 no macOS, com motor GPU LIGADO por
# padrão também no Mac (OpenGL 3.3 core funciona no macOS, embora
# depreciado; reserva CPU automática igual ao Windows). Ajustes
# específicos auditados: VAO próprio (o core profile do macOS é
# estrito e recusa glDrawArrays sem VAO, ao contrário dos drivers
# Windows), formatos RGB empacotados do AVFoundation (BGRA/ARGB/
# RGBA/RGBX/BGRX/XRGB/XBGR) direto p/ textura com troca R/B no
# shader (sem toImage por frame), migração de settings (Mac que
# rodou a v1.8.0 gravou gpu_monitor_b=false pelo padrão antigo;
# versões <1.8.1 no Mac ignoram esse false uma vez). Telão
# estendido sem apagar o painel (show_output_window, sem
# showFullScreen), layout maximizado 1440x900, câmera FaceTime
# com permissão explícita e logo/ícone embutidos: inalterados e
# reverificados.
APP_VERSION = "1.8.1"


def _app_data_dir():
    """Pasta de dados 100% portátil: ao lado do .exe / .py (sem instalação).
    No macOS em .app, o pacote pode estar em local só de leitura, então usa
    ~/Library/Application Support (padrão do macOS)."""
    try:
        if getattr(sys, "frozen", False) and sys.platform == "darwin":
            d = Path.home() / "Library" / "Application Support" / "A_Media_Presenter"
            d.mkdir(parents=True, exist_ok=True)
            return d
        if getattr(sys, "frozen", False):
            base = Path(sys.executable).resolve().parent
        else:
            try:
                base = Path(__file__).resolve().parent
            except Exception:
                base = Path.cwd()
        d = base / "A_Media_Presenter_Data"
        try:
            d.mkdir(parents=True, exist_ok=True)
        except Exception:
            # v1.2.1: executável instalado em pasta só de leitura (ex.: .deb
            # em /usr/bin) — no Linux usa a pasta de dados do usuário.
            if sys.platform.startswith("linux"):
                d = Path.home() / ".local" / "share" / "A_Media_Presenter"
                d.mkdir(parents=True, exist_ok=True)
                return d
            raise
        return d
    except Exception:
        try:
            d = Path.cwd() / "A_Media_Presenter_Data"
            d.mkdir(parents=True, exist_ok=True)
            return d
        except Exception:
            return Path(".")


def log_error(tag, exc=None, text=""):
    """Registra um erro em A_Media_Presenter_Data/app_errors.log (sem travar
    o app se o log falhar). Mantém só os últimos ~200 KB do arquivo."""
    try:
        import traceback
        d = _app_data_dir()
        path = d / "app_errors.log"
        stamp = datetime.now().isoformat(timespec="seconds")
        lines = [f"[{stamp}] {tag}"]
        if text:
            lines.append(str(text))
        if exc is not None:
            lines.append("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
        try:
            if path.is_file() and path.stat().st_size > 200 * 1024:
                old = path.read_text(encoding="utf-8", errors="replace")
                path.write_text(old[-(150 * 1024):], encoding="utf-8")
        except Exception:
            pass
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception:
        pass


# Estilo global — spins/% legíveis, sem corte, nítidos em DPI alto
APP_CONTROL_QSS = """
QWidget {
    font-family: "Segoe UI";
    font-size: 12px;
}
/* Spins: espaço reservado às setas para o valor/% não ficar por baixo */
QSpinBox, QDoubleSpinBox {
    min-height: 28px;
    min-width: 96px;
    padding: 2px 4px 2px 8px;
    border: 1px solid #3A4A5A;
    border-radius: 5px;
    background: #121820;
    color: #E8F0F8;
    selection-background-color: #2A6080;
}
QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #4A90C0;
}
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #3A4A5A;
    border-bottom: 1px solid #2A3A4A;
    border-top-right-radius: 4px;
    background: #1A2430;
}
QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid #3A4A5A;
    border-bottom-right-radius: 4px;
    background: #1A2430;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {
    background: #2A3A4A;
}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
    width: 9px;
    height: 9px;
}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
    width: 9px;
    height: 9px;
}
QComboBox {
    min-height: 28px;
    padding: 2px 28px 2px 8px;
    border: 1px solid #3A4A5A;
    border-radius: 5px;
    background: #121820;
    color: #E8F0F8;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid #3A4A5A;
}
QComboBox QAbstractItemView {
    background: #121820;
    color: #E8F0F8;
    selection-background-color: #2A6080;
    border: 1px solid #3A4A5A;
}
QCheckBox {
    spacing: 6px;
    color: #D0DCE8;
    min-height: 22px;
}
QLabel {
    color: #C8D4E0;
}
QPushButton {
    min-height: 26px;
    padding: 3px 8px;
}
QScrollArea {
    border: none;
    background: transparent;
}
QScrollBar:vertical {
    width: 10px;
    background: #0A1018;
}
QScrollBar::handle:vertical {
    background: #3A5068;
    border-radius: 4px;
    min-height: 24px;
}
"""



def draw_monitor_limit_guides(painter, controller, fx, fy, fw, fh, kind="crono"):
    """Guias discretas: monitores ligados + limite geométrico do alvo selecionado.

    Desenha no frame 16:9 do PVW:
      • badges dos monitores (resolução)
      • retângulo interno = área útil do monitor-alvo (aspecto real)
      • aviso se a fonte atual estouraria a largura naquele monitor
    """
    try:
        infos = controller.list_output_screens_info()
    except Exception:
        infos = []
    if not infos:
        return

    # badges no topo do frame
    painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
    bx = fx + 6
    by = fy + 4
    for inf in infos:
        label = f"{inf['name']} {inf['w']}×{inf['h']}"
        if inf.get("primary"):
            label += "·PC"
        fm = painter.fontMetrics()
        tw = fm.horizontalAdvance(label) + 8
        th = fm.height() + 2
        # destaque se é o alvo atual
        tgt = None
        try:
            tgt = controller.selected_target_screen(kind)
        except Exception:
            tgt = None
        is_target = tgt and (tgt.get("index") == inf["index"] or tgt.get("all"))
        if is_target:
            painter.setBrush(QColor(40, 90, 140, 200))
            painter.setPen(QPen(QColor(120, 180, 255), 1))
        else:
            painter.setBrush(QColor(20, 30, 40, 180))
            painter.setPen(QPen(QColor(80, 100, 120), 1))
        painter.drawRoundedRect(bx, by, tw, th, 3, 3)
        painter.setPen(QColor("#D0E8FF") if is_target else QColor("#8A9AAA"))
        painter.drawText(bx + 4, by + fm.ascent() + 1, label)
        bx += tw + 4
        if bx > fx + fw - 40:
            break

    # retângulo do aspecto do monitor-alvo (limite geométrico)
    try:
        tgt = controller.selected_target_screen(kind)
    except Exception:
        tgt = None
    if not tgt:
        return
    tw_s, th_s = max(1, int(tgt["w"])), max(1, int(tgt["h"]))
    ar_mon = tw_s / float(th_s)
    ar_frame = fw / float(max(1, fh))
    # encaixa o aspecto do monitor dentro do frame do PVW
    if ar_mon > ar_frame:
        lim_w = fw
        lim_h = int(fw / ar_mon)
    else:
        lim_h = fh
        lim_w = int(fh * ar_mon)
    lx = fx + (fw - lim_w) // 2
    ly = fy + (fh - lim_h) // 2
    painter.setBrush(Qt.NoBrush)
    painter.setPen(QPen(QColor(255, 160, 60, 140), 1, Qt.DashLine))
    painter.drawRect(lx, ly, lim_w, lim_h)
    # margem interna 92% = “não estoure”
    mx, my = int(lim_w * 0.04), int(lim_h * 0.04)
    painter.setPen(QPen(QColor(255, 120, 80, 100), 1, Qt.DotLine))
    painter.drawRect(lx + mx, ly + my, lim_w - 2 * mx, lim_h - 2 * my)

    # legenda discreta
    painter.setFont(QFont("Segoe UI", 7))
    painter.setPen(QColor(255, 180, 100, 180))
    tag = f"limite M{tgt['index']+1 if tgt.get('index', -1) >= 0 else '…'} {tw_s}×{th_s}"
    if tgt.get("all"):
        tag = f"limite (maior) {tw_s}×{th_s}"
    painter.drawText(lx + 4, ly + lim_h - 4, tag)



class DigitoCronometro(QWidget):
    """Dígito limpo: número grande no centro (clique cima/baixo e scroll ajustam).
    seconds_attr: 'total_seconds' (principal) ou 'total_seconds_cap' (captura).
    Fonte via stylesheet (QSS global não pode reduzir o tamanho).
    """

    def __init__(self, peso, owner, parent=None, seconds_attr="total_seconds"):
        super().__init__(parent)
        self.peso = int(peso)
        self.owner = owner
        self.seconds_attr = str(seconds_attr or "total_seconds")
        self._digit_color = "#00FFCC"
        self._font_px = 77
        self.setFixedSize(104, 120)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setToolTip("Clique em cima: +  ·  embaixo: −  ·  Scroll: ±")
        self.setCursor(Qt.PointingHandCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(0)

        self.lbl = QLabel("0")
        self.lbl.setAlignment(Qt.AlignCenter)
        self.lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.lbl.setCursor(Qt.PointingHandCursor)
        self.lbl.mousePressEvent = self._on_lbl_click
        lay.addWidget(self.lbl, 1)

        self.setObjectName("DigitoCronometro")
        self._apply_digit_style()

    def _apply_digit_style(self):
        """Aplica cor + font-size no QSS (garante número grande)."""
        col = self._digit_color or "#00FFCC"
        fs = max(24, int(self._font_px))
        try:
            self.lbl.setStyleSheet(
                f"QLabel{{"
                f"  color:{col};"
                f"  background:transparent;"
                f"  border:none;"
                f"  padding:0;"
                f"  font-family: Consolas, 'Courier New', monospace;"
                f"  font-size: {fs}px;"
                f"  font-weight: 900;"
                f"}}"
            )
            self.lbl.setFont(QFont("Consolas", fs, QFont.Bold))
        except Exception:
            pass
        try:
            self.setStyleSheet(
                "QWidget#DigitoCronometro{"
                "  background:#0A1218; border:2px solid #1A3A40; border-radius:14px;"
                "}"
            )
        except Exception:
            pass

    def setText(self, t):
        try:
            self.lbl.setText(str(t))
        except Exception:
            pass

    def setDigitColor(self, col):
        try:
            self._digit_color = str(col or "#00FFCC")
            self._apply_digit_style()
        except Exception:
            pass

    def applySize(self, dw, dh, fs):
        # v1.3.1: pisos baixos — o piso antigo (64 px) impedia os dígitos
        # da captura de caberem na mesma linha do botão ▶ em janelas de
        # 50% (~325 px de viewport) e a fileira cortava os controles.
        try:
            dh = max(56, int(dh))
            dw = max(48, int(dw))
            self._font_px = max(28, int(fs))
            self.setFixedSize(dw, dh)
            self._apply_digit_style()
        except Exception:
            pass

    def text(self):
        try:
            return self.lbl.text()
        except Exception:
            return "0"

    def _get_sec(self):
        return int(getattr(self.owner, self.seconds_attr, 0) or 0)

    def _set_sec(self, v):
        setattr(self.owner, self.seconds_attr, max(0, min(359999, int(v))))

    def _notify(self):
        if self.seconds_attr == "total_seconds_cap":
            try:
                self.owner.atualizar_texto_cronometro_cap()
            except Exception:
                pass
            try:
                self.owner.preview_capture.update()
            except Exception:
                pass
            try:
                for w in getattr(self.owner, "capture_outputs", {}).values():
                    w.update()
            except Exception:
                pass
            try:
                self.owner._update_vidq_total_label()
            except Exception:
                pass
        else:
            self.owner.atualizar_texto_cronometro()
            self.owner.refresh_outputs()

    def _inc(self):
        self._set_sec(self._get_sec() + self.peso)
        self._notify()

    def _dec(self):
        self._set_sec(self._get_sec() - self.peso)
        self._notify()

    def _on_lbl_click(self, event):
        try:
            if event.button() != Qt.LeftButton:
                return
            y = event.position().y() if hasattr(event, "position") else event.y()
            if y < self.lbl.height() / 2:
                self._inc()
            else:
                self._dec()
        except Exception:
            pass

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta == 0:
            delta = event.pixelDelta().y()
        if delta > 0:
            self._inc()
        elif delta < 0:
            self._dec()
        event.accept()



# ---------------------------------------------------------------------------
# Saídas externas (telão) sem apagar o painel de controle — v1.3.8
#
# Relato do Alan (16/12/2026): no Mac, ao escolher a placa de saída, o
# telão recebia o conteúdo mas a tela do Mac ficava preta, sem o painel.
# Duas causas somadas:
#  1) showFullScreen() no macOS usa o fullscreen NATIVO (Space próprio);
#     com "telas separadas" desligado, o macOS apaga a outra tela — a do
#     painel. Correção: no Mac a saída é janela sem moldura ocupando a
#     geometria da tela externa (show comum), sem Space novo.
#  2) Os combos de monitor nasciam no índice 0 (a tela do Mac). No
#     "ABRIR SAÍDAS", as saídas não roteadas (dia da semana/captura)
#     abriam fullscreen preto POR CIMA do painel. Correção: padrão e
#     roteamento salvo degenerado vão para a primeira tela externa;
#     "todos" nunca inclui a tela do painel havendo externa.
# ---------------------------------------------------------------------------

def resolve_output_indices(requested, panel_idx, screen_count, explicit=False):
    """Decide em quais telas uma saída abre. Lógica pura (testável).

    requested: "all", um índice int, ou inválido/None.
    Retorna (indices, redirected, covers_panel):
      indices       telas onde a saída deve abrir (nunca vazia se há tela)
      redirected    True se o pedido apontava para o painel e foi
                    redirecionado para a tela externa
      covers_panel  True se a saída vai cobrir a tela do painel (só com
                    escolha explícita do operador ou tela única)
    """
    n = max(0, int(screen_count or 0))
    if n == 0:
        return ([], False, False)
    panel = panel_idx if isinstance(panel_idx, int) and 0 <= panel_idx < n else 0
    externals = [i for i in range(n) if i != panel]
    if requested == "all":
        # "Todos" = todas as externas; o painel fica livre para operar.
        # Com tela única (ou telão espelhado, que o Qt vê como 1 tela),
        # não há para onde fugir: abre nela e avisa.
        if externals:
            return (externals, False, False)
        return ([panel], False, True)
    try:
        idx = int(requested)
    except Exception:
        idx = -1
    if idx < 0 or idx >= n:
        # Sem escolha válida (padrão/restaurado degenerado): externa se
        # houver, senão a única tela.
        if externals:
            return ([externals[0]], True, False)
        return ([panel], False, True)
    if idx == panel and externals and not explicit:
        # Padrão antigo (índice 0) não é escolha: não cobre o painel.
        return ([externals[0]], True, False)
    return ([idx], False, idx == panel)


def panel_screen_index(screens=None):
    """Índice da tela principal (onde o painel abre por padrão)."""
    try:
        screens = list(screens) if screens is not None else QGuiApplication.screens()
        primary = QGuiApplication.primaryScreen()
        for i, scr in enumerate(screens):
            if primary is not None and scr is primary:
                return i
    except Exception:
        pass
    return 0


def show_output_window(widget, screen_index, fullscreen=True):
    """Mostra uma janela de saída na tela pedida sem apagar o painel.

    macOS: NUNCA showFullScreen (fullscreen nativo cria Space e pode
    apagar a tela do painel); janela sem moldura na geometria exata da
    tela externa. Windows/Linux: comportamento aprovado, inalterado.
    """
    screens = QGuiApplication.screens()
    if not screens:
        return None
    idx = max(0, min(int(screen_index), len(screens) - 1))
    widget._screen_idx = idx
    geo = screens[idx].geometry()
    try:
        if widget.isFullScreen():
            widget.showNormal()
    except Exception:
        pass
    try:
        widget.setScreen(screens[idx])
    except Exception:
        pass
    widget.setGeometry(geo)
    if fullscreen and sys.platform != "darwin":
        widget.showFullScreen()
    else:
        widget.show()
        # Reafirma a geometria depois do show: no Mac, janela sem moldura
        # recém-criada pode nascer deslocada pela barra de menu.
        widget.setGeometry(geo)
    widget.raise_()
    return idx


class OutputDisplay(QWidget):
    """Saída fullscreen em um monitor (role: crono | clock | both)."""

    def __init__(self, controller, role="both", parent=None):
        super().__init__(parent)
        self.controller = controller
        self.role = role
        self.setWindowTitle(f"Saída — {role}")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("background:#000;")
        self._gpu_widget = None
        _gpu_attach(self, controller, "output")
        self._blackout = False
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def set_blackout(self, on: bool):
        self._blackout = bool(on)
        self.update()

    def show_on_screen(self, screen_index: int, fullscreen: bool = True):
        show_output_window(self, screen_index, fullscreen)


    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            try:
                self.controller.emergency_escape()
            except Exception:
                try:
                    self.close()
                except Exception:
                    pass
            event.accept()
            return
        super().keyPressEvent(event)

    def paintEvent(self, event):
        """Sempre desenha cena lógica 1920×1080 e encaixa (letterbox) no monitor."""
        if getattr(self, "_paint_busy", False):
            return
        self._paint_busy = True
        try:
            p = QPainter(self)
            p.fillRect(self.rect(), QColor(0, 0, 0))
            if self._blackout:
                p.end()
                return
            p.setRenderHint(QPainter.Antialiasing)
            p.setRenderHint(QPainter.TextAntialiasing)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            c = self.controller
            img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
            img.setDevicePixelRatio(1.0)
            img.fill(QColor(0, 0, 0).rgb())
            ip = QPainter(img)
            ip.setRenderHint(QPainter.Antialiasing)
            ip.setRenderHint(QPainter.TextAntialiasing)
            try:
                c.paint_crono_clock_scene(ip, CANVAS_W, CANVAS_H, self.role)
            finally:
                ip.end()
            mode = getattr(self.controller, "output_fill_mode", "fit") or "fit"
            ox, oy, dw, dh = place_1080(self.width(), self.height(), mode)
            p.drawImage(QRect(ox, oy, dw, dh), img)
            p.end()
        except Exception:
            pass
        finally:
            self._paint_busy = False


class PreviewCanvas(QWidget):
    """Preview 16:9 com cruz de centro e área segura — o que você vê é o que projeta."""

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setMinimumSize(180, 120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet("background:#0A0E14; border:1px solid #2A4050; border-radius:8px;")
        self.setCursor(Qt.SizeAllCursor)
        self.setToolTip("Arraste textos · Scroll = tamanho · Cruz = centro da projeção")
        self._drag_which = None
        self._frame = (0, 0, 1, 1)
        self._timer = QTimer(self)
        self._timer.setInterval(80)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def _content_frame(self):
        """Área do canvas 1920×1080 dentro do widget (letterbox)."""
        W, H = max(1, self.width()), max(1, self.height())
        ar = CANVAS_W / float(CANVAS_H)
        if W / float(H) > ar:
            fh = H
            fw = int(fh * ar)
        else:
            fw = W
            fh = int(fw / ar)
        fx, fy = (W - fw) // 2, (H - fh) // 2
        self._frame = (fx, fy, fw, fh)
        return self._frame

    def _hit(self, pos):
        """Hit-test independente do tamanho: escolhe o elemento cujo centro
        está mais perto do clique (assim dá para clicar em cronômetro, relógio
        ou aviso mesmo quando um está bem expandido sobre o outro)."""
        c = self.controller
        fx, fy, fw, fh = self._content_frame()
        scale = fw / float(CANVAS_W)
        # ordem de desenho (topo por cima): aviso → relógio → cronômetro
        items = []
        if getattr(c, "aviso_active", False) and (getattr(c, "aviso_text", "") or "").strip():
            items.append(("aviso", c.aviso_text, c.aviso_font, c.pos_aviso))
        if getattr(c, "footer_active", False) and (getattr(c, "footer_text", "") or "").strip():
            items.append(("footer", c.footer_text, c.footer_font, c.pos_footer))
        if c.show_clock:
            items.append(("clock", c.clock_text(), c.font_clock, c.pos_clock))
        if c.show_crono:
            items.append(("crono", c.crono_text(), c.font_crono, c.pos_crono))
        hits = []
        for which, text, size, npos in items:
            if not text:
                continue
            if which == "aviso":
                try:
                    bw, bh = aviso_block_size(text, size, CANVAS_W)
                    tw = max(40, int(bw * scale))
                    th = max(20, int(bh * scale))
                except Exception:
                    ps = max(8, int(size * scale))
                    fm = QFontMetrics(QFont("Segoe UI", ps, QFont.Bold))
                    tw, th = fm.horizontalAdvance(str(text).split("\n")[0]), fm.height() * 2
            else:
                ps = max(8, int(size * scale))
                fm = QFontMetrics(QFont("Segoe UI", ps, QFont.Bold))
                tw, th = fm.horizontalAdvance(text), fm.height()
            cx = fx + int(npos[0] * fw)
            cy = fy + int(npos[1] * fh)
            # padding generoso para facilitar clique em textos grandes
            pad = max(16, int(min(tw, th) * 0.08))
            r = QRect(cx - tw // 2 - pad, cy - th // 2 - pad, tw + 2 * pad, th + 2 * pad)
            if r.contains(pos):
                # distância do clique ao centro do elemento
                dx = pos.x() - cx
                dy = pos.y() - cy
                dist2 = dx * dx + dy * dy
                # área menor = prioridade se distâncias parecidas
                area = max(1, tw * th)
                hits.append((dist2, area, which))
        if not hits:
            return None
        # prioriza o mais próximo do centro; em empate, o de menor área
        hits.sort(key=lambda t: (t[0], t[1]))
        return hits[0][2]

    def paintEvent(self, event):
        """PVW = exatamente a cena 1920×1080 que vai ao telão (WYSIWYG)."""
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), QColor(10, 14, 20))
        ox, oy, dw, dh = letterbox_1080(p, self.width(), self.height())
        img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
        img.setDevicePixelRatio(1.0)
        img.fill(QColor(0, 0, 0).rgb())
        ip = QPainter(img)
        ip.setRenderHint(QPainter.Antialiasing)
        ip.setRenderHint(QPainter.TextAntialiasing)
        try:
            self.controller.paint_crono_clock_scene(ip, CANVAS_W, CANVAS_H, "both")
        finally:
            ip.end()
        p.drawImage(QRect(ox, oy, dw, dh), img)
        # moldura + etiqueta
        p.setPen(QPen(QColor(50, 80, 110), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(ox, oy, dw, dh)
        # cruz de centro no frame 1080
        cx, cy = ox + dw // 2, oy + dh // 2
        p.setPen(QPen(QColor(255, 200, 60, 120), 1, Qt.DotLine))
        p.drawLine(ox + 8, cy, ox + dw - 8, cy)
        p.drawLine(cx, oy + 8, cx, oy + dh - 8)
        # safe 90%
        sx, sy = int(dw * 0.05), int(dh * 0.05)
        p.setPen(QPen(QColor(40, 90, 60, 160), 1, Qt.DashLine))
        p.drawRect(ox + sx, oy + sy, dw - 2 * sx, dh - 2 * sy)
        p.setPen(QColor(120, 160, 200))
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_which = self._hit(e.position().toPoint())

    def mouseMoveEvent(self, e):
        if not self._drag_which:
            return
        fx, fy, fw, fh = self._content_frame()
        x = e.position().x() - fx
        y = e.position().y() - fy
        nx = x / max(1, fw)
        ny = y / max(1, fh)
        c = self.controller
        if self._drag_which == "crono":
            nx, ny = clamp_norm_pos(c.crono_text(), c.font_crono, nx, ny)
            c.pos_crono = (nx, ny)
        elif self._drag_which == "aviso":
            nx, ny = clamp_aviso_pos(c.aviso_text, c.aviso_font, nx, ny)
            c.pos_aviso = (nx, ny)
        else:
            nx, ny = clamp_norm_pos(c.clock_text(), c.font_clock, nx, ny)
            c.pos_clock = (nx, ny)
        c.refresh_outputs()
        self.update()

    def mouseReleaseEvent(self, e):
        self._drag_which = None

    def wheelEvent(self, e):
        which = self._hit(e.position().toPoint()) or "crono"
        delta = 4 if e.angleDelta().y() > 0 else -4
        c = self.controller
        if which == "aviso":
            c.aviso_font = max(24, min(900, int(c.aviso_font) + delta * 4))
            try:
                c.spin_aviso_font.blockSignals(True)
                c.spin_aviso_font.setValue(c.aviso_font)
                c.spin_aviso_font.blockSignals(False)
            except Exception:
                pass
            nx, ny = clamp_aviso_pos(c.aviso_text, c.aviso_font, *c.pos_aviso)
            c.pos_aviso = (nx, ny)
        else:
            if which == "crono":
                c.font_crono = max(24, min(900, c.font_crono + delta * 4))
                c.spin_font_crono.blockSignals(True)
                c.spin_font_crono.setValue(c.font_crono)
                c.spin_font_crono.blockSignals(False)
            else:
                c.font_clock = max(16, min(900, c.font_clock + delta * 4))
                try:
                    c.spin_font_clock.blockSignals(True)
                    c.spin_font_clock.setValue(c.font_clock)
                    c.spin_font_clock.blockSignals(False)
                except Exception:
                    pass
        c.refresh_outputs()
        self.update()


class WeekdayOutput(QWidget):
    """Dia da semana em tela cheia."""

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Dia da semana")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("background:#000;")
        self._blackout = False
        self._timer = QTimer(self)
        self._timer.setInterval(500)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def set_blackout(self, on: bool):
        self._blackout = bool(on)
        self.update()

    def show_on_screen(self, screen_index: int, fullscreen: bool = True):
        show_output_window(self, screen_index, fullscreen)


    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            try:
                self.controller.emergency_escape()
            except Exception:
                try:
                    self.close()
                except Exception:
                    pass
            event.accept()
            return
        super().keyPressEvent(event)

    def paintEvent(self, event):
        """Dia/data/hora em canvas 1920×1080 + letterbox (sem vazamento)."""
        if getattr(self, "_paint_busy", False):
            return
        self._paint_busy = True
        try:
            p = QPainter(self)
            p.fillRect(self.rect(), QColor(0, 0, 0))
            if self._blackout:
                p.end()
                return
            p.setRenderHint(QPainter.Antialiasing)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
            img.setDevicePixelRatio(1.0)
            img.fill(QColor(0, 0, 0).rgb())
            ip = QPainter(img)
            ip.setRenderHint(QPainter.Antialiasing)
            try:
                self.controller.paint_weekday_scene(ip, CANVAS_W, CANVAS_H)
            finally:
                ip.end()
            ox, oy, dw, dh = letterbox_1080(p, self.width(), self.height())
            p.drawImage(QRect(ox, oy, dw, dh), img)
            p.end()
        except Exception:
            pass
        finally:
            self._paint_busy = False




class ComposePreviewCanvas(QWidget):
    """PVW dia/data/hora — cada elemento arrastável individualmente."""

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setMinimumSize(180, 120)
        self.setStyleSheet("background:#0A0E14; border:1px solid #2A4050; border-radius:6px;")
        self.setCursor(Qt.SizeAllCursor)
        self.setToolTip(
            "Clique e arraste cada elemento (dia, data ou hora) separadamente.\n"
            "Scroll = tamanho do elemento sob o cursor · PVW 1920×1080 = telão"
        )
        self._drag_which = None  # "name" | "date" | "time"
        self._frame = (0, 0, 1, 1)
        self._timer = QTimer(self)
        self._timer.setInterval(120)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def _content_frame(self):
        W, H = max(1, self.width()), max(1, self.height())
        ar = CANVAS_W / float(CANVAS_H)
        if W / float(H) > ar:
            fh = H
            fw = int(fh * ar)
        else:
            fw = W
            fh = int(fw / ar)
        fx, fy = (W - fw) // 2, (H - fh) // 2
        self._frame = (fx, fy, fw, fh)
        return self._frame

    def _hit(self, pos):
        """Retorna 'name' | 'date' | 'time' do elemento sob o clique."""
        c = self.controller
        fx, fy, fw, fh = self._content_frame()
        scale = fw / float(CANVAS_W)
        family = getattr(c, "weekday_font_family", "Segoe UI")
        bold = bool(getattr(c, "weekday_bold", True))
        candidates = []
        if getattr(c, "weekday_show_name", True):
            candidates.append((
                "name", c.weekday_text(),
                max(24, int(getattr(c, "weekday_font_size", 120))),
                getattr(c, "pos_weekday", (0.5, 0.42)),
            ))
        if getattr(c, "weekday_show_date", False):
            candidates.append((
                "date", c.weekday_date_text(),
                max(18, int(getattr(c, "weekday_date_size", 56))),
                getattr(c, "pos_weekday_date", (0.5, 0.58)),
            ))
        if getattr(c, "weekday_show_time", False):
            candidates.append((
                "time", c.clock_text(),
                max(18, int(getattr(c, "weekday_time_size", 64))),
                getattr(c, "pos_weekday_time", (0.5, 0.72)),
            ))
        if getattr(c, "weekday_text_active", False) and (getattr(c, "weekday_text_content", "") or "").strip():
            candidates.append((
                "text",
                (getattr(c, "weekday_text_content", "") or " ")[:80],
                max(16, int(getattr(c, "weekday_text_font", 48) or 48)),
                getattr(c, "pos_weekday_text", (0.5, 0.88)),
            ))
        hits = []
        for which, text, size, npos in candidates:
            if not text:
                continue
            ps = max(8, int(size * scale))
            font = QFont(family, ps)
            font.setBold(bold)
            fm = QFontMetrics(font)
            # bloco multi-linha aproximado para o texto livre
            if which == "text":
                lines = str(text).split("\n")[:6] or [" "]
                tw = max(fm.horizontalAdvance(ln) for ln in lines) if lines else fm.horizontalAdvance(" ")
                th = fm.height() * max(1, len(lines))
            else:
                tw, th = fm.horizontalAdvance(str(text)), fm.height()
            cx = fx + int(float(npos[0]) * fw)
            cy = fy + int(float(npos[1]) * fh)
            pad = max(12, int(min(max(tw, 40), max(th, 20)) * 0.15))
            r = QRect(cx - tw // 2 - pad, cy - th // 2 - pad, tw + 2 * pad, th + 2 * pad)
            if r.contains(pos):
                dx = pos.x() - cx
                dy = pos.y() - cy
                hits.append((dx * dx + dy * dy, which))
        if not hits:
            return None
        hits.sort(key=lambda t: t[0])
        return hits[0][1]

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), QColor(10, 14, 20))
        ox, oy, dw, dh = letterbox_1080(p, self.width(), self.height())
        self._frame = (ox, oy, dw, dh)
        img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
        img.setDevicePixelRatio(1.0)
        img.fill(QColor(0, 0, 0).rgb())
        ip = QPainter(img)
        ip.setRenderHint(QPainter.Antialiasing)
        try:
            self.controller.paint_weekday_scene(ip, CANVAS_W, CANVAS_H)
        finally:
            ip.end()
        p.drawImage(QRect(ox, oy, dw, dh), img)
        p.setPen(QPen(QColor(50, 80, 110), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(ox, oy, dw, dh)
        p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_which = self._hit(e.position().toPoint())

    def mouseMoveEvent(self, e):
        if not self._drag_which:
            return
        fx, fy, fw, fh = self._content_frame()
        nx = (e.position().x() - fx) / max(1, fw)
        ny = (e.position().y() - fy) / max(1, fh)
        nx = max(0.02, min(0.98, nx))
        ny = max(0.02, min(0.98, ny))
        c = self.controller
        which = self._drag_which
        if which == "name":
            try:
                nx, ny = clamp_norm_pos(c.weekday_text(), int(getattr(c, "weekday_font_size", 120)), nx, ny)
            except Exception:
                pass
            c.pos_weekday = (nx, ny)
        elif which == "date":
            try:
                nx, ny = clamp_norm_pos(c.weekday_date_text(), int(getattr(c, "weekday_date_size", 56)), nx, ny)
            except Exception:
                pass
            c.pos_weekday_date = (nx, ny)
        elif which == "time":
            try:
                nx, ny = clamp_norm_pos(c.clock_text(), int(getattr(c, "weekday_time_size", 64)), nx, ny)
            except Exception:
                pass
            c.pos_weekday_time = (nx, ny)
        elif which == "text":
            try:
                nx, ny = clamp_norm_pos(
                    getattr(c, "weekday_text_content", "") or " ",
                    int(getattr(c, "weekday_text_font", 48) or 48),
                    nx, ny,
                )
            except Exception:
                pass
            c.pos_weekday_text = (nx, ny)
        try:
            for w in c.weekday_outputs.values():
                w.update()
        except Exception:
            pass
        self.update()

    def mouseReleaseEvent(self, e):
        self._drag_which = None

    def wheelEvent(self, e):
        c = self.controller
        delta = 6 if e.angleDelta().y() > 0 else -6
        which = self._hit(e.position().toPoint()) if hasattr(e, "position") else None
        if which == "date":
            c.weekday_date_size = max(16, min(300, int(getattr(c, "weekday_date_size", 56)) + delta))
            try:
                c.spin_weekday_date_size.blockSignals(True)
                c.spin_weekday_date_size.setValue(c.weekday_date_size)
                c.spin_weekday_date_size.blockSignals(False)
            except Exception:
                pass
        elif which == "time":
            c.weekday_time_size = max(16, min(300, int(getattr(c, "weekday_time_size", 64)) + delta))
            try:
                c.spin_weekday_time_size.blockSignals(True)
                c.spin_weekday_time_size.setValue(c.weekday_time_size)
                c.spin_weekday_time_size.blockSignals(False)
            except Exception:
                pass
        elif which == "text":
            c.weekday_text_font = max(16, min(300, int(getattr(c, "weekday_text_font", 48)) + delta))
            try:
                c.spin_weekday_text_font.blockSignals(True)
                c.spin_weekday_text_font.setValue(c.weekday_text_font)
                c.spin_weekday_text_font.blockSignals(False)
            except Exception:
                pass
        else:
            c.weekday_font_size = max(24, min(900, int(getattr(c, "weekday_font_size", 120)) + delta))
            try:
                c.spin_weekday_size.blockSignals(True)
                c.spin_weekday_size.setValue(c.weekday_font_size)
                c.spin_weekday_size.blockSignals(False)
            except Exception:
                pass
        try:
            c._weekday_style()
        except Exception:
            pass
        try:
            c._weekday_compose()
        except Exception:
            pass
        self.update()
        e.accept()





def letterbox_1080(painter, window_w, window_h):
    """Retorna (ox, oy, dw, dh) para desenhar conteúdo 1920×1080 dentro da janela (fit)."""
    ar = CANVAS_W / float(CANVAS_H)
    if window_w / max(1, window_h) > ar:
        dh = window_h
        dw = int(dh * ar)
    else:
        dw = window_w
        dh = int(dw / ar)
    ox = (window_w - dw) // 2
    oy = (window_h - dh) // 2
    return ox, oy, dw, dh


def place_1080(window_w, window_h, mode="fit"):
    """Posiciona canvas 1920×1080 no monitor.
    mode='fit' → letterbox (proporção)
    mode='stretch' → preenche tela inteira (pode distorcer)
    mode='fill' → cover (corta bordas, sem faixas)
    """
    mode = (mode or "fit").lower().strip()
    ww, hh = max(1, int(window_w)), max(1, int(window_h))
    ar = CANVAS_W / float(CANVAS_H)
    if mode == "stretch":
        return 0, 0, ww, hh
    if mode == "fill":
        # cover: preenche e corta
        if ww / float(hh) < ar:
            dh = hh
            dw = int(dh * ar)
        else:
            dw = ww
            dh = int(dw / ar)
        ox = (ww - dw) // 2
        oy = (hh - dh) // 2
        return ox, oy, dw, dh
    # fit (letterbox)
    if ww / float(hh) > ar:
        dh = hh
        dw = int(dh * ar)
    else:
        dw = ww
        dh = int(dw / ar)
    ox = (ww - dw) // 2
    oy = (hh - dh) // 2
    return ox, oy, dw, dh


def _font_1080(font_px, family="Segoe UI", bold=True, italic=False, underline=False):
    """Fonte do canvas 1080p com família, estilos e nitidez."""
    fam = str(family or "Segoe UI") or "Segoe UI"
    f = QFont(fam)
    # fallback se a família não existir no PC
    try:
        if not QFont(fam).exactMatch():
            f = QFont("Segoe UI")
            if not f.exactMatch():
                f = QFont("Arial")
    except Exception:
        pass
    f.setBold(bool(bold))
    f.setItalic(bool(italic))
    f.setUnderline(bool(underline))
    f.setPixelSize(max(12, int(font_px)))
    try:
        f.setStyleStrategy(QFont.PreferAntialias)
        f.setHintingPreference(QFont.PreferFullHinting)
    except Exception:
        pass
    return f


def text_size_1080(text, font_px, canvas_w=CANVAS_W, margin_px=32,
                   family="Segoe UI", bold=True, italic=False, underline=False):
    """Largura/altura do bloco de texto (com quebra de linha e parágrafos)."""
    text = str(text or "")
    if not text.strip():
        fm = QFontMetrics(_font_1080(font_px, family=family, bold=bold, italic=italic, underline=underline))
        return 1, max(1, fm.height())
    max_w = max(80, int(canvas_w) - 2 * int(margin_px))
    lines = wrap_text_lines(text, font_px, max_w, family=family, bold=bold, italic=italic, underline=underline)
    fm = QFontMetrics(_font_1080(font_px, family=family, bold=bold, italic=italic, underline=underline))
    line_h = fm.height() + max(4, int(font_px * 0.12))
    block_w = 0
    for ln in lines:
        block_w = max(block_w, fm.horizontalAdvance(ln) if ln else 0)
    block_w = min(max_w, max(block_w, 40))
    block_h = line_h * max(1, len(lines))
    return max(1, block_w), max(1, block_h)


def clamp_norm_pos(text, font_px, nx, ny, canvas_w=CANVAS_W, canvas_h=CANVAS_H, margin_px=0):
    """Centro (nx,ny): bloco inteiro dentro do canvas; margin=0 permite tocar as extremidades."""
    try:
        margin_px = max(0, int(margin_px))
    except Exception:
        margin_px = 0
    # margin_px=0 deve permanecer 0 (não usar "or 8" — 0 é válido)
    tw, th = text_size_1080(text, font_px, canvas_w, margin_px)
    tw = min(float(tw), float(canvas_w))
    th = min(float(th), float(canvas_h))
    half_w = tw / 2.0
    half_h = th / 2.0
    min_cx = margin_px + half_w
    max_cx = canvas_w - margin_px - half_w
    min_cy = margin_px + half_h
    max_cy = canvas_h - margin_px - half_h
    if min_cx > max_cx:
        nx = 0.5
    else:
        cx = float(nx) * canvas_w
        cx = max(min_cx, min(max_cx, cx))
        nx = cx / float(canvas_w)
    if min_cy > max_cy:
        ny = 0.5
    else:
        cy = float(ny) * canvas_h
        cy = max(min_cy, min(max_cy, cy))
        ny = cy / float(canvas_h)
    return nx, ny


def draw_overlay_text_1080(
    painter, text, color, font_px, nx, ny,
    canvas_w=CANVAS_W, canvas_h=CANVAS_H,
    family="Segoe UI", bold=True, italic=False, underline=False, align="center",
):
    """Texto multi-linha com fonte/estilo (negrito, itálico, sublinhado, alinhamento).
    margin=0 permite posicionar até as extremidades da janela 1080p."""
    text = str(text or "")
    if not text.strip():
        return
    margin = 0
    max_w = max(80, canvas_w - 2 * max(margin, 8))
    font = _font_1080(font_px, family=family, bold=bold, italic=italic, underline=underline)
    painter.setFont(font)
    fm = painter.fontMetrics()
    lines = wrap_text_lines(
        text, font_px, max_w, family=family, bold=bold, italic=italic, underline=underline
    )
    line_h = fm.height() + max(4, int(font_px * 0.12))
    block_h = line_h * max(1, len(lines))
    block_w = 0
    for ln in lines:
        block_w = max(block_w, fm.horizontalAdvance(ln) if ln else 0)
    block_w = min(max_w, max(block_w, 40))
    cx = float(nx) * canvas_w
    cy = float(ny) * canvas_h
    x0 = int(cx - block_w / 2)
    y0 = int(cy - block_h / 2)
    if block_w >= canvas_w:
        x0 = (canvas_w - block_w) // 2
    else:
        x0 = max(0, min(canvas_w - block_w, x0))
    if block_h >= canvas_h:
        y0 = (canvas_h - block_h) // 2
    else:
        y0 = max(0, min(canvas_h - block_h, y0))
    painter.setPen(QColor(color))
    y = y0
    align = (align or "center").lower()
    for ln in lines:
        tw = fm.horizontalAdvance(ln) if ln else 0
        if align == "left":
            tx = x0
        elif align == "right":
            tx = x0 + block_w - tw
        else:
            tx = x0 + (block_w - tw) // 2
        painter.drawText(tx, y + fm.ascent(), ln)
        y += line_h




_WRAP_CACHE = {}


def wrap_text_lines(text, font_px, max_width_px, family="Segoe UI", bold=True, italic=False, underline=False):
    """Quebra texto em linhas (parágrafos) para caber em max_width_px.

    v1.7.3: cacheado — overlay é redesenhado a cada composto e a
    quebra (métricas por palavra) não muda entre frames iguais.
    """
    _key = (str(text or ""), int(font_px), int(max_width_px),
            family, bool(bold), bool(italic), bool(underline))
    _hit = _WRAP_CACHE.get(_key)
    if _hit is not None:
        return list(_hit)
    font = _font_1080(font_px, family=family, bold=bold, italic=italic, underline=underline)
    fm = QFontMetrics(font)
    lines = []
    for para in str(text or "").replace("\r\n", "\n").split("\n"):
        para = para.strip() if para.strip() or lines else para
        if not para:
            lines.append("")
            continue
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if fm.horizontalAdvance(trial) <= max_width_px:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # palavra maior que a largura: corta
                if fm.horizontalAdvance(w) > max_width_px:
                    chunk = ""
                    for ch in w:
                        if fm.horizontalAdvance(chunk + ch) <= max_width_px:
                            chunk += ch
                        else:
                            if chunk:
                                lines.append(chunk)
                            chunk = ch
                    cur = chunk
                else:
                    cur = w
        if cur:
            lines.append(cur)
    out = lines if lines else [""]
    if len(_WRAP_CACHE) > 64:
        _WRAP_CACHE.clear()
    _WRAP_CACHE[_key] = list(out)
    return out


def draw_aviso_block_1080(painter, text, color, font_px, nx, ny, canvas_w=CANVAS_W, canvas_h=CANVAS_H):
    """Aviso multi-linha (parágrafos) centrado, com clamp nas bordas 1080p."""
    text = str(text or "").strip()
    if not text:
        return
    margin = 32
    max_w = max(80, canvas_w - 2 * margin)
    font = _font_1080(font_px)
    painter.setFont(font)
    fm = painter.fontMetrics()
    lines = wrap_text_lines(text, font_px, max_w)
    line_h = fm.height() + max(4, int(font_px * 0.12))
    block_h = line_h * max(1, len(lines))
    # largura real do bloco
    block_w = 0
    for ln in lines:
        block_w = max(block_w, fm.horizontalAdvance(ln) if ln else 0)
    block_w = min(max_w, max(block_w, 40))
    cx = float(nx) * canvas_w
    cy = float(ny) * canvas_h
    x0 = int(cx - block_w / 2)
    y0 = int(cy - block_h / 2)
    x0 = max(margin, min(canvas_w - margin - block_w, x0))
    y0 = max(margin, min(canvas_h - margin - block_h, y0))
    # sem caixa/sombra translúcida — só o texto sobre o fundo da cena
    painter.setPen(QColor(color))
    y = y0
    for ln in lines:
        tw = fm.horizontalAdvance(ln) if ln else 0
        painter.drawText(x0 + (block_w - tw) // 2, y + fm.ascent(), ln)
        y += line_h


def aviso_block_size(text, font_px, canvas_w=CANVAS_W):
    margin = 32
    max_w = max(80, canvas_w - 2 * margin)
    lines = wrap_text_lines(text, font_px, max_w)
    fm = QFontMetrics(_font_1080(font_px))
    line_h = fm.height() + max(4, int(font_px * 0.12))
    block_h = line_h * max(1, len(lines))
    block_w = 0
    for ln in lines:
        block_w = max(block_w, fm.horizontalAdvance(ln) if ln else 0)
    return min(max_w, max(block_w, 40)), block_h


def clamp_aviso_pos(text, font_px, nx, ny, canvas_w=CANVAS_W, canvas_h=CANVAS_H):
    """Aviso: pode tocar as bordas sem vazar."""
    return clamp_norm_pos(text, font_px, nx, ny, canvas_w, canvas_h, margin_px=0)

def crop_image_to_aspect(img, ar_w, ar_h):
    """Recorte central (cópia) — use source_rect_for_aspect no paint de vídeo ao vivo."""
    if img is None or img.isNull():
        return img
    r = source_rect_for_aspect(img.width(), img.height(), ar_w, ar_h)
    try:
        return img.copy(r)
    except Exception:
        return img


def source_rect_for_aspect(iw, ih, ar_w, ar_h):
    """Retângulo de origem centrado na proporção pedida — SEM copiar pixels."""
    iw, ih = max(1, int(iw)), max(1, int(ih))
    target = float(ar_w) / float(max(1, ar_h))
    src_ar = iw / float(ih)
    if abs(src_ar - target) < 0.02:
        return QRect(0, 0, iw, ih)
    if src_ar > target:
        nw = max(1, int(ih * target))
        x = (iw - nw) // 2
        return QRect(x, 0, nw, ih)
    nh = max(1, int(iw / target))
    y = (ih - nh) // 2
    return QRect(0, y, iw, nh)


def draw_shaped_media(painter, src, shape, scale, pos, canvas_w, canvas_h, is_qimage=True, smooth=True):
    """Desenha mídia com formato (full/circle/square/vertical) sem copiar frames."""
    if src is None:
        return
    try:
        if src.isNull():
            return
    except Exception:
        return
    shape = (shape or "full").lower()
    iw, ih = max(1, src.width()), max(1, src.height())
    if shape == "vertical":
        src_r = source_rect_for_aspect(iw, ih, 9, 16)
    elif shape in ("square", "circle"):
        src_r = source_rect_for_aspect(iw, ih, 1, 1)
    else:
        src_r = QRect(0, 0, iw, ih)
    pw, ph = max(1, src_r.width()), max(1, src_r.height())
    sc = _clamp_shape_scale(scale)
    rect = camera_dest_rect(pw, ph, shape, sc, pos, canvas_w, canvas_h)
    # v1.7.3: mídia ao vivo sem suavização (custo por frame na GUI);
    # imagem estática mantém a suavização de sempre
    painter.setRenderHint(QPainter.SmoothPixmapTransform, bool(smooth))
    if shape == "circle":
        painter.save()
        path = QPainterPath()
        path.addEllipse(QRectF(rect))
        painter.setClipPath(path)
        if is_qimage:
            painter.drawImage(rect, src, src_r)
        else:
            painter.drawPixmap(rect, src, src_r)
        painter.restore()
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 200), 3))
        painter.drawEllipse(rect)
    else:
        if is_qimage:
            painter.drawImage(rect, src, src_r)
        else:
            painter.drawPixmap(rect, src, src_r)
        if shape in ("square", "vertical"):
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(QColor(255, 255, 255, 90), 2))
            painter.drawRoundedRect(rect, 10, 10)


def _clamp_shape_scale(scale):
    """Zoom amplo: ~6% até preencher a tela e close-up."""
    try:
        return max(0.06, min(3.0, float(scale or 1.0)))
    except Exception:
        return 1.0


def camera_dest_rect(pw, ph, shape, scale, pos, canvas_w, canvas_h):
    """Retângulo de destino no canvas 1080p — scale alto preenche a tela."""
    nx, ny = pos if pos else (0.5, 0.5)
    scale = _clamp_shape_scale(scale)
    shape = (shape or "full").lower()
    if shape == "vertical":
        dh = int(canvas_h * 1.0 * scale)
        dw = int(dh * 9 / 16)
    elif shape in ("square", "circle"):
        side = int(min(canvas_w, canvas_h) * 1.0 * scale)
        dw = dh = side
    else:
        ar = pw / float(max(1, ph))
        if canvas_w / float(max(1, canvas_h)) > ar:
            dh = int(canvas_h * scale)
            dw = int(dh * ar)
        else:
            dw = int(canvas_w * scale)
            dh = int(dw / ar)
    dw = max(8, min(int(dw), int(canvas_w * 1.35)))
    dh = max(8, min(int(dh), int(canvas_h * 1.35)))
    cx = float(nx) * canvas_w
    cy = float(ny) * canvas_h
    x = int(cx - dw / 2)
    y = int(cy - dh / 2)
    if dw >= canvas_w:
        x = max(int(canvas_w - dw), min(0, x))
    else:
        x = max(0, min(canvas_w - dw, x))
    if dh >= canvas_h:
        y = max(int(canvas_h - dh), min(0, y))
    else:
        y = max(0, min(canvas_h - dh, y))
    return QRect(x, y, dw, dh)


def camera_size_for_shape(shape, scale, canvas_w=CANVAS_W, canvas_h=CANVAS_H, frame_ar=16/9):
    """Tamanho real (dw, dh) igual ao usado em camera_dest_rect."""
    scale = _clamp_shape_scale(scale)
    shape = (shape or "full").lower()
    if shape == "vertical":
        dh = int(canvas_h * 1.0 * scale)
        dw = int(dh * 9 / 16)
    elif shape in ("square", "circle"):
        side = int(min(canvas_w, canvas_h) * 1.0 * scale)
        dw = dh = side
    else:
        ar = max(0.1, float(frame_ar or (16 / 9)))
        if canvas_w / float(max(1, canvas_h)) > ar:
            dh = int(canvas_h * scale)
            dw = int(dh * ar)
        else:
            dw = int(canvas_w * scale)
            dh = int(dw / ar)
    dw = max(8, min(int(dw), int(canvas_w * 1.35)))
    dh = max(8, min(int(dh), int(canvas_h * 1.35)))
    return dw, dh


def clamp_camera_norm(nx, ny, scale, shape, frame_ar=16/9, canvas_w=CANVAS_W, canvas_h=CANVAS_H):
    """Centro normalizado: movimento livre até as bordas (e pan no close-up)."""
    dw, dh = camera_size_for_shape(shape, scale, canvas_w, canvas_h, frame_ar)
    # no close-up (maior que a tela) permite pan; senão só até a borda
    if dw >= canvas_w:
        min_cx = canvas_w - dw / 2.0
        max_cx = dw / 2.0
        if min_cx > max_cx:
            min_cx, max_cx = max_cx, min_cx
        cx = float(nx) * canvas_w
        cx = max(min_cx, min(max_cx, cx))
        nx = cx / float(canvas_w)
    else:
        min_cx = dw / 2.0
        max_cx = canvas_w - dw / 2.0
        cx = float(nx) * canvas_w
        cx = max(min_cx, min(max_cx, cx))
        nx = cx / float(canvas_w)
    if dh >= canvas_h:
        min_cy = canvas_h - dh / 2.0
        max_cy = dh / 2.0
        if min_cy > max_cy:
            min_cy, max_cy = max_cy, min_cy
        cy = float(ny) * canvas_h
        cy = max(min_cy, min(max_cy, cy))
        ny = cy / float(canvas_h)
    else:
        min_cy = dh / 2.0
        max_cy = canvas_h - dh / 2.0
        cy = float(ny) * canvas_h
        cy = max(min_cy, min(max_cy, cy))
        ny = cy / float(canvas_h)
    return nx, ny


def clamp_rect_inside(x, y, dw, dh, canvas_w, canvas_h):
    """Garante que o retângulo fique inteiro dentro do canvas (não vaza)."""
    dw = max(1, int(dw))
    dh = max(1, int(dh))
    if dw >= canvas_w:
        x = (canvas_w - dw) // 2
    else:
        x = max(0, min(canvas_w - dw, int(x)))
    if dh >= canvas_h:
        y = (canvas_h - dh) // 2
    else:
        y = max(0, min(canvas_h - dh, int(y)))
    return x, y, dw, dh


def clamp_layer_norm(nx, ny, scale, ar, canvas_w=CANVAS_W, canvas_h=CANVAS_H):
    """Centro normalizado: toca bordas/cantos sem vazar."""
    scale = max(0.08, min(2.0, float(scale or 0.5)))
    ar = max(0.05, float(ar or 1.0))
    if canvas_w / float(max(1, canvas_h)) > ar:
        dh = canvas_h * scale
        dw = dh * ar
    else:
        dw = canvas_w * scale
        dh = dw / ar
    dw = min(float(dw), float(canvas_w))
    dh = min(float(dh), float(canvas_h))
    if dw >= canvas_w - 0.5:
        nx = 0.5
    else:
        min_cx = dw / 2.0
        max_cx = canvas_w - dw / 2.0
        cx = max(min_cx, min(max_cx, float(nx) * canvas_w))
        nx = cx / float(canvas_w)
    if dh >= canvas_h - 0.5:
        ny = 0.5
    else:
        min_cy = dh / 2.0
        max_cy = canvas_h - dh / 2.0
        cy = max(min_cy, min(max_cy, float(ny) * canvas_h))
        ny = cy / float(canvas_h)
    return nx, ny




def _bg_c_abstract_frame(kind, t, w=BG_C_FRAME_W, h=BG_C_FRAME_H):
    """Frame de um fundo abstrato do Monitor C (v1.7.0).

    Fundo PRETO e traços discretos/escuros de propósito: é fundo
    para dia/data/hora/texto, não pode competir com a escrita.
    t = segundos desde que ligou; cada padrão evolui devagar e
    fecha o ciclo em ~210 s (loop equivalente a 3-4 min) sem
    nenhum arquivo de vídeo/GIF embutido. Determinístico (sem
    random por frame): partículas/pontos usam hash do índice.
    Custo: 1 frame 960x540 a ~15 fps, só com o fundo ligado.
    """
    img = QImage(w, h, QImage.Format_RGB32)
    img.fill(QColor(0, 0, 0))

    def _col(hue, alpha=150, sat=0.88, val=0.98):
        # v1.7.1: paleta viva girando devagar (mais cores), mas
        # sempre sobre preto e com alpha discreto p/ a escrita.
        c = QColor.fromHsvF((float(hue) + float(t or 0.0) * 0.008) % 1.0,
                            sat, val)
        c.setAlpha(max(0, min(255, int(alpha))))
        return c
    p = QPainter(img)
    try:
        p.setRenderHint(QPainter.Antialiasing, True)
        tt = float(t or 0.0)
        ph = (tt % 210.0) / 210.0 * 2.0 * math.pi  # ciclo ~3,5 min
        kind = str(kind or "ondas")
        if kind == "ondas":
            for k in range(7):
                col = _col(k / 7.0, 120)
                p.setPen(QPen(col, 3))
                y0 = h * (0.18 + 0.11 * k)
                amp = h * 0.045
                prev = None
                for x in range(0, w + 16, 16):
                    y = y0 + amp * math.sin(
                        x / w * 4.2 * math.pi + ph * 3 + k * 0.9)
                    if prev is not None:
                        p.drawLine(prev[0], int(prev[1]), x, int(y))
                    prev = (x, y)
        elif kind == "particulas":
            for i in range(200):
                hx = ((i * 2654435761) % 10000) / 10000.0
                hy = ((i * 40503) % 10000) / 10000.0
                drift = (tt * (4 + (i % 5)) + i * 37) % (h + 40)
                x = hx * w + 14 * math.sin(ph * 2 + i)
                y = (hy * h + drift) % (h + 20) - 10
                r = 1 + (i % 3)
                tw = 0.45 + 0.55 * abs(math.sin(ph * 4 + i * 1.7))
                p.setPen(Qt.NoPen)
                p.setBrush(_col((i % 12) / 12.0, int(200 * tw)))
                p.drawEllipse(int(x), int(y), r * 3, r * 3)
        elif kind == "grade":
            horizon = int(h * 0.42)
            for i in range(-10, 11):
                p.setPen(QPen(_col((i + 10) / 21.0, 150), 2))
                x_bot = w / 2 + i * w * 0.16
                p.drawLine(int(w / 2 + i * 8), horizon, int(x_bot), h)
            off = (tt * 26) % 44
            for j in range(12):
                y = horizon + int(((j * 44 + off) ** 1.35) / 22)
                if y < h:
                    p.setPen(QPen(_col(j / 12.0, 150), 2))
                    p.drawLine(0, y, w, y)
            p.setPen(QPen(_col(0.83, 170), 3))
            p.drawLine(0, horizon, w, horizon)
        elif kind == "circulos":
            cx, cy = w // 2, h // 2
            for k in range(9):
                r = int(((k * 58 + tt * 14) % 520))
                if r < 8:
                    continue
                a = max(0, 130 - r // 4)
                p.setPen(QPen(_col(k / 9.0, a + 40), 3))
                p.setBrush(Qt.NoBrush)
                p.drawEllipse(cx - r, cy - int(r * 0.62),
                              r * 2, int(r * 1.24))
        elif kind == "aurora":
            for k in range(5):
                col = _col(k / 5.0, 38, 0.85, 0.72)
                p.setPen(Qt.NoPen)
                p.setBrush(col)
                prev_top = []
                for x in range(0, w + 24, 24):
                    y = h * (0.22 + 0.10 * k) + h * 0.07 * math.sin(
                        x / w * 3.0 * math.pi + ph * 2 + k * 1.3)
                    prev_top.append((x, y))
                path = QPainterPath()
                path.moveTo(prev_top[0][0], prev_top[0][1])
                for x, y in prev_top[1:]:
                    path.lineTo(x, y)
                for x, y in reversed(prev_top):
                    path.lineTo(x, y + h * 0.16)
                path.closeSubpath()
                p.drawPath(path)
        elif kind == "linhas":
            pts = []
            for i in range(16):
                hx = ((i * 2246822519) % 10000) / 10000.0
                hy = ((i * 3266489917) % 10000) / 10000.0
                x = hx * w + 30 * math.sin(ph * 2 + i * 2.1)
                y = hy * h + 24 * math.cos(ph * 2 + i * 1.6)
                pts.append((x, y))
            for i, (x1, y1) in enumerate(pts):
                for x2, y2 in pts[i + 1:]:
                    d = math.hypot(x1 - x2, y1 - y2)
                    if d < w * 0.30:
                        a = int(110 * (1 - d / (w * 0.30)))
                        p.setPen(QPen(_col((i % 10) / 10.0, a + 30), 2))
                        p.drawLine(int(x1), int(y1), int(x2), int(y2))
                p.setPen(Qt.NoPen)
                p.setBrush(_col((i % 10) / 10.0, 205))
                p.drawEllipse(int(x1) - 3, int(y1) - 3, 6, 6)
        elif kind == "espiral":
            cx, cy = w / 2.0, h / 2.0
            for arm in range(3):
                prev = None
                for j in range(90):
                    ang = j * 0.16 + ph * 3 + arm * 2.094
                    r = j * (min(w, h) * 0.0062)
                    x = cx + r * math.cos(ang) * 1.45
                    y = cy + r * math.sin(ang) * 0.82
                    if prev is not None:
                        p.setPen(QPen(_col(arm / 3.0 + j / 220.0, 150), 3))
                        p.drawLine(int(prev[0]), int(prev[1]), int(x), int(y))
                    prev = (x, y)
        elif kind == "triangulos":
            for i in range(26):
                hx = ((i * 2246822519) % 10000) / 10000.0
                hy = ((i * 3266489917) % 10000) / 10000.0
                x = hx * w + 26 * math.sin(ph * 2 + i * 1.9)
                y = (hy * h - tt * (9 + (i % 5) * 4)) % (h + 90) - 45
                sz = 16 + (i % 5) * 11
                ang = ph * 2 + i
                pts = []
                for k in range(3):
                    a = ang + k * 2.094
                    pts.append((x + sz * math.cos(a), y + sz * math.sin(a)))
                p.setPen(QPen(_col(i / 13.0, 165), 3))
                p.setBrush(_col(i / 13.0, 34))
                path = QPainterPath()
                path.moveTo(pts[0][0], pts[0][1])
                path.lineTo(pts[1][0], pts[1][1])
                path.lineTo(pts[2][0], pts[2][1])
                path.closeSubpath()
                p.drawPath(path)
        elif kind == "bolhas":
            for i in range(46):
                hx = ((i * 2654435761) % 10000) / 10000.0
                r = 7 + (i % 7) * 6
                x = hx * w + 18 * math.sin(ph * 2 + i * 1.4)
                y = h + r - ((tt * (16 + (i % 6) * 7) + i * 83)
                             % (h + 2 * r + 40))
                p.setPen(QPen(_col(i / 11.0, 175), 3))
                p.setBrush(_col(i / 11.0, 30))
                p.drawEllipse(int(x - r), int(y - r), r * 2, r * 2)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(255, 255, 255, 90))
                p.drawEllipse(int(x - r * 0.45), int(y - r * 0.55), 6, 6)
        elif kind == "diagonais":
            off = (tt * 90) % 150
            for k in range(-8, 18):
                x = k * 92 + off
                p.setPen(QPen(_col(k / 14.0, 105), 15))
                p.drawLine(int(x), h, int(x + h * 0.55), 0)
                p.setPen(QPen(_col(k / 14.0 + 0.5, 150), 3))
                p.drawLine(int(x + 24), h, int(x + 24 + h * 0.55), 0)
        elif kind == "caleidoscopio":
            cx, cy = w / 2.0, h / 2.0
            for seg in range(12):
                base = seg * math.pi / 6.0 + ph * 1.5
                for j in range(5):
                    r = 42 + j * 58 + 16 * math.sin(ph * 3 + j + seg)
                    x = cx + r * math.cos(base) * 1.5
                    y = cy + r * math.sin(base) * 0.85
                    sz = 13 + j * 7
                    p.setPen(QPen(_col(seg / 12.0 + j / 20.0, 170), 3))
                    p.setBrush(_col(seg / 12.0 + j / 20.0, 40))
                    p.drawEllipse(int(x - sz), int(y - sz), sz * 2, sz * 2)
        else:  # pontos
            cols = max(10, w // 46)
            for c in range(cols):
                speed = 22 + (c * 37) % 40
                head = (tt * speed + c * 173) % (h + 260) - 130
                for j in range(9):
                    y = head - j * 26
                    if 0 <= y < h:
                        a = max(0, 150 - j * 17)
                        p.setPen(Qt.NoPen)
                        p.setBrush(_col((c % 10) / 10.0, a + 35))
                        p.drawEllipse(c * 46 + 18, int(y), 7, 7)
    finally:
        p.end()
    return img


def _cadence_accept(now, state, min_dt):
    """Aceite por balde de fichas (v1.7.3): (aceita?, novo estado).

    O aceite antigo ("< min_dt desde o último") descartava o
    frame regular de 30 fps que chegasse adiantado por jitter do
    backend — ritmo irregular = micro-engasgo. Aqui as fichas
    acumulam a 1/min_dt por segundo (teto 2): fonte de 30 fps
    com jitter passa inteira, fonte de 60 fps é limitada a
    ~32 fps sem derivar, e pausa longa não vira rajada.
    Estado = (fichas, último instante).
    """
    tokens, last = state if state else (1.0, 0.0)
    if last <= 0.0:
        return True, (0.0, now)
    tokens = min(2.0, tokens + (now - last) / float(min_dt))
    if tokens >= 1.0:
        return True, (tokens - 1.0, now)
    return False, (tokens, now)


def _mosaic_frame_limits(sw, sh):
    """(intervalo mínimo, pesado) pelo PESO REAL da fonte (v1.6.4).

    Pixels totais, não maior lado: 1080x1920 (vertical de celular)
    pesa igual a 1920x1080; 1440x2560 e 2160x3840 são pesados e
    ganham teto de fps menor + aviso discreto. Qualquer resolução/
    orientação entra num degrau — o programa ajusta sozinho.
    """
    px = max(0, int(sw or 0)) * max(0, int(sh or 0))
    for max_px, min_dt, heavy in MOSAIC_FRAME_TIERS:
        if px <= max_px:
            return min_dt, heavy
    return MOSAIC_FRAME_TIER_MAX


def _mosaic_display_size(frame):
    """Tamanho EXIBIDO do frame (rotação de celular aplicada).

    Vídeo de celular costuma vir guardado deitado (1920x1080) com
    rotação nos metadados: frame.size() é o guardado e só o
    surfaceFormat().rotation() revela a orientação real.
    Retorna (largura, altura, rotação em graus 0/90/180/270).
    """
    try:
        sz = frame.size()
        w, h = int(sz.width()), int(sz.height())
    except Exception:
        return 0, 0, 0
    rot = 0
    try:
        name = str(frame.surfaceFormat().rotation())
        if "270" in name:
            rot = 270
        elif "180" in name:
            rot = 180
        elif "90" in name:
            rot = 90
    except Exception:
        rot = 0
    if rot in (90, 270):
        return h, w, rot
    return w, h, rot


# Tabelas da conversão 10->8 bits dos planos já reduzidos:
# amostra v (0..1023, little-endian) vira v>>2 =
# (byte baixo >> 2) | ((byte alto & 3) << 6).
_MOSAIC_10BIT_LO = bytes(i >> 2 for i in range(256))
_MOSAIC_10BIT_HI = bytes((i & 3) << 6 for i in range(256))

# Planos por formato: (subamostra x, subamostra y, bytes por amostra
# da imagem do plano). A imagem do plano é só um veículo de escala:
# Grayscale8 (1 byte), RGB16 (2 bytes, par UV ou amostra 10-bit) e
# RGB32 (4 bytes, par UV 10-bit) — a escala "nearest" copia a
# unidade inteira, sem misturar U com V.
_MOSAIC_PLANE_SPECS = {}


def _mosaic_plane_specs():
    if _MOSAIC_PLANE_SPECS or QVideoFrameFormat is None:
        return _MOSAIC_PLANE_SPECS
    PF = QVideoFrameFormat.PixelFormat
    specs = {
        # Y, U, V — o formato do decoder por software (FFmpeg)
        PF.Format_YUV420P: [(1, 1, 1), (2, 2, 1), (2, 2, 1)],
        PF.Format_YV12: [(1, 1, 1), (2, 2, 1), (2, 2, 1)],
        PF.Format_YUV422P: [(1, 1, 1), (2, 1, 1), (2, 1, 1)],
        # Y + UV entrelaçado — o formato típico de decoder por
        # hardware (D3D11VA no Windows, VideoToolbox no Mac)
        PF.Format_NV12: [(1, 1, 1), (2, 2, 2)],
        PF.Format_NV21: [(1, 1, 1), (2, 2, 2)],
        # 10-bit (HEVC de celular): amostras de 16 bits
        PF.Format_P010: [(1, 1, 2), (2, 2, 4)],
        PF.Format_YUV420P10: [(1, 1, 2), (2, 2, 2), (2, 2, 2)],
    }
    _MOSAIC_PLANE_SPECS.update(specs)
    return _MOSAIC_PLANE_SPECS


def _mosaic_convert_frame_planes(frame, fit, lane_w=MOSAIC_LANE_W,
                                 lane_h=MOSAIC_CANVAS_H, buf_cache=None):
    """Converte o frame para o tile da faixa SEM converter o cheio.
    lane_w = largura atual da vertical (v1.7.0: 426 com 3
    verticais, 639 com 2, 1278 com 1 em tela cheia).

    v1.6.4: reduz os planos YUV direto para o tamanho final da
    faixa (426x720 no crop; tamanho do encaixe no fit), com a
    rotação de celular aplicada nessa escala barata, e só então
    converte YUV->RGB no tamanho pequeno. Medido: ~3 ms/frame
    independente da fonte (1080x1920, 1440x2560, 2160x3840 e
    rotação), contra ~12 ms (1080x1920) a ~90 ms (2160x3840) do
    toImage() do frame inteiro + giro em resolução cheia.

    Retorna QImage do conteúdo da faixa, ou None quando o formato/
    caminho não é suportado (o chamador cai no caminho antigo).
    """
    if QVideoFrameFormat is None or QVideoFrame is None:
        return None
    try:
        fmt_src = frame.surfaceFormat()
        spec = _mosaic_plane_specs().get(fmt_src.pixelFormat())
        if not spec or frame.planeCount() != len(spec):
            return None
        if fmt_src.isMirrored():
            return None
        try:
            if str(fmt_src.scanLineDirection()).endswith("BottomToTop"):
                return None
        except Exception:
            pass
        w = int(frame.size().width())
        h = int(frame.size().height())
        if w < 2 or h < 2:
            return None
        vp = fmt_src.viewport()
        if (vp.x() or vp.y() or vp.width() != w or vp.height() != h):
            return None  # viewport recortado: caminho antigo decide
        disp_w, disp_h, rot = _mosaic_display_size(frame)
        strip_ar = lane_w / float(lane_h)
        if fit in ("fit", "box"):
            # "box" (v1.7.2, captura/câmera): encaixa inteiro na
            # caixa lane_w x lane_h, sem cortar nada.
            scale = min(lane_w / float(disp_w),
                        lane_h / float(disp_h))
            if fit == "box":
                scale = min(1.0, scale)  # captura: nunca amplia
            dest_w = max(2, int(disp_w * scale) & ~1)
            dest_h = max(2, int(disp_h * scale) & ~1)
            crop = QRect(0, 0, disp_w, disp_h)
        else:
            dest_w, dest_h = lane_w, lane_h
            if disp_w / float(disp_h) > strip_ar:
                cw = max(2, int(disp_h * strip_ar))
                crop = QRect((disp_w - cw) // 2, 0, cw, disp_h)
            else:
                ch = max(2, int(disp_w / strip_ar))
                crop = QRect(0, (disp_h - ch) // 2, disp_w, ch)
        img_fmt = {1: QImage.Format_Grayscale8,
                   2: QImage.Format_RGB16,
                   4: QImage.Format_RGB32}
        # v1.7.3: frame de saída criado ANTES dos planos p/ desenhar
        # cada plano já no stride dele — a cópia final vira 1 slice
        # (antes: loop Python linha a linha quando o stride não
        # casava, ex. faixa de 426px: 720+360 iterações/frame).
        PF = QVideoFrameFormat.PixelFormat
        to_8bit = fmt_src.pixelFormat() == PF.Format_YUV420P10
        dest_format = (PF.Format_YUV420P if to_8bit
                       else fmt_src.pixelFormat())
        fmt = QVideoFrameFormat(QSize(dest_w, dest_h), dest_format)
        for setter, getter in (
                ("setColorSpace", "colorSpace"),
                ("setColorRange", "colorRange"),
                ("setColorTransfer", "colorTransfer"),
                ("setYCbCrColorSpace", "yCbCrColorSpace")):
            try:
                getattr(fmt, setter)(getattr(fmt_src, getter)())
            except Exception:
                pass
        out_frame = QVideoFrame(fmt)
        if not out_frame.map(QVideoFrame.MapMode.WriteOnly):
            return None
        try:
            out_bpl = [out_frame.bytesPerLine(pl)
                       for pl in range(len(spec))]
        except Exception:
            out_bpl = [0] * len(spec)
        if not frame.map(QVideoFrame.MapMode.ReadOnly):
            out_frame.unmap()
            return None
        try:
            small = []   # (QImage, buffer) — buffer mantém a imagem viva
            for pl, (sx, sy, unit) in enumerate(spec):
                pw = (w + sx - 1) // sx      # amostras do plano guardado
                ph = (h + sy - 1) // sy
                pdw = (disp_w + sx - 1) // sx  # amostras exibidas
                pdh = (disp_h + sy - 1) // sy
                tw = (dest_w + sx - 1) // sx
                th = (dest_h + sy - 1) // sy
                pcx = crop.x() * pdw / float(disp_w)
                pcy = crop.y() * pdh / float(disp_h)
                pcw = max(1.0, crop.width() * pdw / float(disp_w))
                pch = max(1.0, crop.height() * pdh / float(disp_h))
                kx, ky = tw / pcw, th / pch
                if rot == 90:
                    tr = QTransform(0, ky, -kx, 0,
                                    (ph - 1 - pcx) * kx, -pcy * ky)
                elif rot == 270:
                    tr = QTransform(0, -ky, kx, 0,
                                    -pcx * kx, (pw - 1 - pcy) * ky)
                elif rot == 180:
                    tr = QTransform(-kx, 0, 0, -ky,
                                    (pw - 1 - pcx) * kx,
                                    (ph - 1 - pcy) * ky)
                else:
                    tr = QTransform(kx, 0, 0, ky, -pcx * kx, -pcy * ky)
                plane = QImage(frame.bits(pl), pw, ph,
                               frame.bytesPerLine(pl), img_fmt[unit])
                # stride alvo: o do frame de saída (cópia 1 slice);
                # no 10-bit, linha exata p/ o empacotamento ser direto
                row = tw * unit
                tbpl = row if to_8bit else max(row, out_bpl[pl])
                # v1.7.4: buffer reutilizado entre frames (mesma
                # thread do motor): sem alocar ~0,5 MB/frame/faixa
                buf = None
                if buf_cache is not None:
                    buf = buf_cache.get((pl, tbpl, th, unit))
                    if buf is None or len(buf) != tbpl * th:
                        buf = bytearray(tbpl * th)
                        buf_cache[(pl, tbpl, th, unit)] = buf
                if buf is None:
                    buf = bytearray(tbpl * th)
                out = QImage(buf, tw, th, tbpl, img_fmt[unit])
                if out.isNull():
                    out = QImage(tw, th, img_fmt[unit])
                    buf = None
                p = QPainter(out)
                try:
                    p.setRenderHint(QPainter.SmoothPixmapTransform, False)
                    p.setTransform(tr)
                    p.drawImage(0, 0, plane)
                finally:
                    p.end()
                small.append((out, buf))
        finally:
            frame.unmap()
        try:
            for pl, (sx, sy, unit) in enumerate(spec):
                img, buf = small[pl]
                bpl = out_frame.bytesPerLine(pl)
                mv = memoryview(out_frame.bits(pl))
                row = img.width() * unit
                if to_8bit:
                    # amostras de 10 bits (2 bytes) -> 8 bits (>>2),
                    # já no tamanho da faixa; tabelas + OR de inteiros
                    # grandes fazem isso em C, sem loop por pixel.
                    if buf is not None:
                        packed = bytes(buf)
                    else:
                        raw = img.bits()
                        ibpl = img.bytesPerLine()
                        packed = b"".join(
                            bytes(raw[y * ibpl:y * ibpl + row])
                            for y in range(img.height()))
                    lo = packed[0::2].translate(_MOSAIC_10BIT_LO)
                    hi = packed[1::2].translate(_MOSAIC_10BIT_HI)
                    conv = (int.from_bytes(lo, "little")
                            | int.from_bytes(hi, "little")
                            ).to_bytes(len(lo), "little")
                    row8 = img.width()
                    if bpl == row8:
                        mv[:len(conv)] = conv
                    else:
                        for y in range(img.height()):
                            mv[y * bpl:y * bpl + row8] = \
                                conv[y * row8:(y + 1) * row8]
                elif buf is not None and len(buf) <= len(mv):
                    mv[:len(buf)] = buf
                else:
                    raw = img.bits()
                    ibpl = img.bytesPerLine()
                    if ibpl == bpl:
                        mv[:ibpl * img.height()] = \
                            raw[:ibpl * img.height()]
                    else:
                        for y in range(img.height()):
                            mv[y * bpl:y * bpl + row] = \
                                raw[y * ibpl:y * ibpl + row]
        finally:
            out_frame.unmap()
        img = out_frame.toImage()
        if img is None or img.isNull():
            return None
        return img
    except Exception:
        return None


class _MosaicEngine(QObject):
    """MOTOR dedicado do mosaico (v1.6.0; 3 espaços na v1.6.1).

    Por que existe: na v1.5.1 a conversão de cada frame (toImage em
    resolução cheia + escala) e a composição 1920x1080 ainda rodavam
    na thread da interface — medido ~7,5 ms por frame 1080p detalhado
    só de conversão; com 2-3 vídeos a GUI saturava e o programa
    travava/ficava pesado no notebook sem GPU dedicada.

    Desenho do motor:
    - Thread própria (QThread). A GUI NUNCA converte nem compõe vídeo
      do mosaico: o callback do QVideoSink (DirectConnection, roda na
      thread do backend de mídia) só guarda o frame numa "caixa de
      correio" (mailbox) de 1 lugar por faixa — frame novo substitui o
      anterior, atrasado é descartado, nada enfileira. Custo medido do
      callback: ~0,01 ms.
    - A decodificação em si já roda nas threads do backend FFmpeg do
      Qt (com aceleração de hardware quando a máquina oferece:
      D3D11VA no Windows/Iris Xe, VideoToolbox no Mac); o motor tira
      da GUI a parte que faltava: conversão de formato, escala/corte
      da faixa e composição das 2 faixas.
    - Ritmo fixo e econômico: compõe no máx. ~30x/s e SÓ quando há
      frame novo ou mudança de estado (vídeo pausado = custo zero).
      Canvas interno 1280x720 (faixa de 640x720): a faixa vertical
      cortada de um vídeo 1080p tem ~607px de largura útil, então
      640px não perde detalhe real e corta o trabalho de composição
      e de exibição pela metade em relação a 1920x1080. Na v1.6.1 o
      canvas é 1278x720: 3 faixas iguais de 426px (Vídeo 1 | Vídeo 2 |
      foto/fundo/texto). O 3º espaço chega como tile estático pronto
      (cacheado na GUI, 1 render por mudança) e o motor só o copia no
      canvas quando compõe — custo zero por frame para foto/texto.
    - Frame aceito por faixa com teto de fps conforme o peso da
      fonte (normal ~30, >720p ~25, >1080p ~20, 4K ~15); o excesso é
      pulado ANTES de qualquer conversão.
    - v1.6.4 (qualquer vídeo, qualquer resolução/formato): o teto é
      por PIXELS TOTAIS (vertical de celular pesa igual ao
      horizontal equivalente) e fica TRAVADO na inserção — definido
      pelo primeiro frame da faixa e mantido até trocar o vídeo,
      sem oscilar resolução/ritmo durante a reprodução. A faixa
      exibida é sempre 426x720 (resolução estável no telão). A
      conversão reduz os planos YUV direto para a faixa
      (_mosaic_convert_frame_planes): nada de converter/girar o
      frame inteiro, seja vertical, horizontal, 4K ou HEVC.
    - Buffers reutilizados: tile por faixa e canvas em rotação tripla
      (o canvas entregue à GUI nunca é o que está sendo desenhado).
    - Sem binário novo: só PySide6/Qt Multimedia, igual ao resto do
      programa — empacota no PyInstaller Windows/Mac como já empacota.
    """

    frame_ready = Signal(object, object, object)  # (canvas, tiles, gens)
    _wake = Signal()  # v1.7.3: submit acorda o motor (queued entre threads)

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()
        self._mailbox = [None, None]        # QVideoFrame mais novo/faixa
        self._mailbox_t = [0.0, 0.0]
        self._last_accept_t = [0.0, 0.0]
        self._next_due = [(1.0, 0.0), (1.0, 0.0)]  # balde de fichas
        self._ticking = False
        self._wake.connect(self._on_wake,
                           Qt.ConnectionType.QueuedConnection)
        # v1.7.4 pacing: apresentar as verticais JUNTAS no ritmo
        # da fonte (antes cada uma acordava o motor: 60 saídas/s
        # fora de fase p/ fontes de 30 fps = picotado no telão)
        self._deadline = 0.0
        self._period = [0.0, 0.0]      # período estimado por faixa
        self._last_submit_t = [0.0, 0.0]
        self.stats_present_ms = []     # intervalos de apresentação
        self._last_present_t = 0.0
        self._buf_caches = [{}, {}]
        # v1.7.4 modo produção adaptativo: escala do canvas interno
        self._scale = 1.0
        self._canvas_w, self._canvas_h = MOSAIC_CANVAS_W, MOSAIC_CANVAS_H
        # versão de cada espaço + versão desenhada em cada buffer do
        # pool: compõe só a vertical que mudou (foto estática e
        # vídeo pausado custam zero mesmo com o outro tocando)
        self._tile_ver = [0, 0, 0]
        self._canvas_ver = []
        self.stats_out_t = []               # instantes de saída (fps diag)
        self._tiles = [None, None, None]    # QImage 426x720 por espaço
        self._tile_dirty = [True, True, True]
        self._lane_has_video = [False, False]
        self._fit = "crop"
        self._enabled = False
        self._dirty = True
        self._timer = None
        self._canvas_pool = []
        self._canvas_idx = 0
        # medições (lidas pela GUI/testes)
        self.stats_compose_ms = []
        self.stats_convert_ms = []
        self.stats_frames_in = [0, 0]
        self.stats_frames_dropped = [0, 0]
        self.stats_plane_converts = [0, 0]   # v1.6.4: caminho leve
        self.stats_fallback_converts = [0, 0]
        self.heavy = [False, False]         # fonte pesada (aviso discreto)
        self.source_size = [(0, 0), (0, 0)]  # tamanho EXIBIDO da fonte
        # v1.6.4: ajuste da faixa TRAVADO na inserção (1º frame):
        # teto de fps estável, sem oscilar durante a reprodução.
        self._lane_min_dt = [None, None]
        self.lane_min_dt = [MOSAIC_FRAME_MIN_DT, MOSAIC_FRAME_MIN_DT]
        self._lane_gen = [0, 0]  # geração por faixa (anti-canvas velho)
        # v1.7.0: posição/visibilidade das 3 verticais. order =
        # espaços (0/1 vídeos, 2 foto) da esquerda p/ direita;
        # visible desligada sai da tela e as restantes dividem o
        # canvas (2 -> 639px cada; 1 -> 1278px tela cheia), com o
        # frame reconvertido na largura nova (sem distorcer).
        self._order = [0, 1, 2]
        self._visible = [True, True, True]
        self._space_w = [MOSAIC_LANE_W] * MOSAIC_SPACES
        self._last_frame = [None, None]  # p/ reconverter ao mudar layout

    # -- lado GUI/backend (thread-safe, custo ~microssegundos) --------
    def submit_frame(self, i, frame):
        """Guarda o frame mais novo da faixa; descarta o excesso.

        Roda na thread do backend (DirectConnection): NÃO pode tocar
        em widget nem converter imagem aqui.
        """
        try:
            if frame is None or not frame.isValid():
                return False
            # tamanho EXIBIDO (rotação de celular aplicada): o peso
            # é o mesmo guardado ou exibido, mas o aviso mostra a
            # resolução que o Alan reconhece (ex.: 1080x1920).
            sw, sh, _rot = _mosaic_display_size(frame)
            now = time.time()
            with self._lock:
                if self._lane_min_dt[i] is None and sw and sh:
                    # ajuste definido na inserção e MANTIDO: o teto
                    # não muda no meio da reprodução (estabilidade),
                    # mesmo se a fonte variar de tamanho/fps.
                    min_dt, heavy = _mosaic_frame_limits(sw, sh)
                    self._lane_min_dt[i] = min_dt
                    self.lane_min_dt[i] = min_dt
                    self.heavy[i] = heavy
                    self.source_size[i] = (sw, sh)
                min_dt = self._lane_min_dt[i] or MOSAIC_FRAME_MIN_DT
                ok, due = _cadence_accept(now, self._next_due[i], min_dt)
                self._next_due[i] = due
                if not ok:
                    self.stats_frames_dropped[i] += 1
                    return False
                if self._last_submit_t[i] > 0:
                    _dt = now - self._last_submit_t[i]
                    if 0.010 <= _dt <= 0.120:
                        self._period[i] = (_dt if not self._period[i]
                                           else self._period[i] * 0.8
                                           + _dt * 0.2)
                self._last_submit_t[i] = now
                self._last_accept_t[i] = now
                if self._mailbox[i] is not None:
                    self.stats_frames_dropped[i] += 1  # substituído
                self._mailbox[i] = frame
                self._mailbox_t[i] = now
                self.stats_frames_in[i] += 1
            self._wake.emit()   # converte já, sem esperar o timer
            return True
        except Exception:
            return False

    def set_enabled(self, on):
        with self._lock:
            self._enabled = bool(on)
            self._dirty = True
        self._wake.emit()

    def set_fit(self, fit):
        with self._lock:
            self._fit = "fit" if str(fit).lower() == "fit" else "crop"
            self._tile_dirty = [True, True, True]
            # reconverte o último frame já no novo encaixe (vídeo
            # pausado também atualiza, sem esperar frame novo)
            for i in range(MOSAIC_LANES):
                if self._last_frame[i] is not None:
                    self._mailbox[i] = self._last_frame[i]
            self._dirty = True
        self._wake.emit()

    def set_layout(self, order, visible):
        """v1.7.0: ordem + quais verticais aparecem.

        Retorna a largura (px no canvas) de cada espaço. Pelo
        menos 1 vertical sempre visível. Quem muda de largura
        tem o tile refeito do último frame (sem distorcer e sem
        esperar o próximo frame — pausado também atualiza).
        """
        try:
            order = [int(x) for x in (order or [])]
        except Exception:
            order = []
        if sorted(order) != [0, 1, 2]:
            order = [0, 1, 2]
        visible = [bool(v) for v in (list(visible or []) + [True] * 3)[:3]]
        if not any(visible):
            visible[order[0]] = True
        shown = [sp for sp in order if visible[sp]]
        base = self._canvas_w // len(shown)
        rest = self._canvas_w - base * len(shown)
        widths = [MOSAIC_LANE_W] * MOSAIC_SPACES
        for k, sp in enumerate(shown):
            widths[sp] = base + (1 if k < rest else 0)
        with self._lock:
            self._order = order
            self._visible = visible
            for i in range(MOSAIC_LANES):
                if widths[i] != self._space_w[i]:
                    self._tiles[i] = None
                    if self._last_frame[i] is not None:
                        self._mailbox[i] = self._last_frame[i]
                    self._tile_dirty[i] = True
            self._space_w = widths
            self._tile_dirty = [True, True, True]
            self._dirty = True
            self._tile_ver = [v + 1 for v in self._tile_ver]
            self._deadline = 0.0   # layout muda já, sem esperar pacing
        self._wake.emit()
        return list(widths)

    def set_scale(self, scale):
        """Modo produção adaptativo (v1.7.4): escala do canvas
        interno (1.0 / 0.75 / 0.5). Fluidez primeiro: canvas
        menor = conversão/composição/GUI proporcionalmente mais
        leves; o telão amplia na apresentação. Retorna (w, h)."""
        scale = max(0.4, min(1.0, float(scale or 1.0)))
        with self._lock:
            if abs(scale - self._scale) < 0.01:
                return self._canvas_w, self._canvas_h
            self._scale = scale
            self._canvas_w = max(320, int(MOSAIC_CANVAS_W * scale) & ~1)
            self._canvas_h = max(180, int(MOSAIC_CANVAS_H * scale) & ~1)
            order, visible = list(self._order), list(self._visible)
        widths = self.set_layout(order, visible)
        with self._lock:
            self._canvas_pool = []
            self._canvas_ver = []
            self._tiles = [None, None, self._tiles[2]]
            for i in range(MOSAIC_LANES):
                if self._last_frame[i] is not None:
                    self._mailbox[i] = self._last_frame[i]
            self._tile_dirty = [True, True, True]
            self._tile_ver = [v + 1 for v in self._tile_ver]
            self._dirty = True
            self._deadline = 0.0
        self._wake.emit()
        return self._canvas_w, self._canvas_h

    @property
    def scale(self):
        return self._scale

    def canvas_size(self):
        return self._canvas_w, self._canvas_h

    def layout(self):
        with self._lock:
            return (list(self._order), list(self._visible),
                    list(self._space_w))

    def set_lane(self, i, has_video):
        with self._lock:
            self._lane_gen[i] += 1
            gen = self._lane_gen[i]
            self._lane_has_video[i] = bool(has_video)
            # troca/remoção: frame e tile do vídeo anterior não vazam
            self._mailbox[i] = None
            self._last_frame[i] = None
            self._tiles[i] = None
            self.heavy[i] = False
            self.source_size[i] = (0, 0)
            self._lane_min_dt[i] = None   # novo vídeo, novo ajuste
            self.lane_min_dt[i] = MOSAIC_FRAME_MIN_DT
            self._last_accept_t[i] = 0.0
            self._next_due[i] = (1.0, 0.0)
            self._tile_dirty[i] = True
            self._tile_ver[i] += 1
            self._dirty = True
        self._wake.emit()
        return gen

    def set_tile_image(self, i, img):
        """Tile pronto de vídeo (frame sintético/teste ou 1º frame)."""
        with self._lock:
            self._tiles[i] = img
            if i < MOSAIC_LANES:
                self._lane_has_video[i] = img is not None
            self._tile_dirty[i] = True
            self._tile_ver[i] += 1
            self._dirty = True
        self._wake.emit()

    def set_static_tile(self, img):
        """v1.6.1: tile pronto do 3º espaço (foto/fundo/texto).

        Renderizado 1x por mudança fora do motor (cache na GUI) e só
        copiado no canvas quando o motor compõe — nunca redesenhado
        por frame, então foto/texto não pesam nada na reprodução.
        """
        with self._lock:
            self._tiles[MOSAIC_SPACES - 1] = img
            self._tile_dirty[MOSAIC_SPACES - 1] = True
            self._tile_ver[MOSAIC_SPACES - 1] += 1
            self._dirty = True
        self._wake.emit()

    # -- lado worker (thread do motor) --------------------------------
    @Slot()
    def start(self):
        if self._timer is None:
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.setTimerType(Qt.TimerType.PreciseTimer)
            self._timer.timeout.connect(self._on_wake)
            # rede de segurança: acorda mesmo sem submit novo
            self._safety = QTimer(self)
            self._safety.setInterval(250)
            self._safety.timeout.connect(self._on_wake)
            self._safety.start()

    @Slot()
    def stop(self):
        try:
            if self._timer is not None:
                self._timer.stop()
            if getattr(self, "_safety", None) is not None:
                self._safety.stop()
        except Exception:
            pass

    def _pace_dt(self):
        """Ritmo de apresentação = fonte ativa mais lenta (clamp
        31..50 ms): 30 fps apresenta a 33 ms, 25 fps a 40 ms —
        intervalos REGULARES, sem o padrão 16/33/50 do picotado."""
        now = time.time()
        periods = [self._period[i] for i in range(MOSAIC_LANES)
                   if self._period[i] and now - self._last_submit_t[i] < 0.3]
        if not periods:
            return 1.0 / 30.0
        return max(0.031, min(0.050, max(periods)))

    @Slot()
    def _on_wake(self):
        if self._ticking:
            return
        with self._lock:
            has = self._dirty or any(f is not None for f in self._mailbox)
            deadline = self._deadline
        if not has:
            return
        now = time.time()
        if deadline and now < deadline - 0.002:
            # segura até o deadline p/ a outra vertical chegar e
            # as duas apresentarem juntas (latência máx. 1 frame)
            if self._timer is None:
                self.start()   # timer preguiçoso (motor sem start)
            if self._timer is not None:
                self._timer.start(max(1, int((deadline - now) * 1000)))
            return
        self._tick()

    def _convert_lane(self, i, frame):
        """Converte+recorta/escala o frame para o tile da faixa
        (largura atual da vertical: 426/639/1278 x 720).

        v1.6.4: caminho leve por planos YUV primeiro (qualquer
        resolução/orientação, ~3 ms); formato sem caminho leve cai
        no toImage() antigo. A faixa é SEMPRE 426x720 (estável).
        """
        t0 = time.perf_counter()
        lane_w = self._space_w[i]
        lane_h = self._canvas_h
        img = _mosaic_convert_frame_planes(
            frame, self._fit, lane_w, lane_h,
            buf_cache=self._buf_caches[i])
        if img is not None and not img.isNull():
            self.stats_plane_converts[i] += 1
            if (self._fit != "fit" and img.width() == lane_w
                    and img.height() == lane_h):
                self._tiles[i] = img   # já é o tile pronto
            else:
                tile = self._tiles[i]
                if (tile is None or tile.width() != lane_w
                        or tile.height() != lane_h):
                    tile = QImage(lane_w, lane_h, QImage.Format_RGB32)
                    self._tiles[i] = tile
                tile.fill(QColor(8, 10, 16))
                p = QPainter(tile)
                try:
                    p.setRenderHint(QPainter.SmoothPixmapTransform, False)
                    p.drawImage(
                        QRect((lane_w - img.width()) // 2,
                              (lane_h - img.height()) // 2,
                              img.width(), img.height()), img)
                finally:
                    p.end()
            self.stats_convert_ms.append(
                (time.perf_counter() - t0) * 1000)
            if len(self.stats_convert_ms) > 240:
                del self.stats_convert_ms[:120]
            return True
        self.stats_fallback_converts[i] += 1
        img = frame.toImage()
        if img is None or img.isNull():
            return False
        tile = self._tiles[i]
        if (tile is None or tile.width() != lane_w
                or tile.height() != lane_h):
            tile = QImage(lane_w, lane_h, QImage.Format_RGB32)
            self._tiles[i] = tile
        if self._fit == "fit":
            tile.fill(QColor(8, 10, 16))
        p = QPainter(tile)
        try:
            p.setRenderHint(QPainter.SmoothPixmapTransform, False)
            pw, ph = max(1, img.width()), max(1, img.height())
            if self._fit == "fit":
                scale = min(lane_w / float(pw), lane_h / float(ph))
                dw = max(1, int(pw * scale))
                dh = max(1, int(ph * scale))
                p.drawImage(QRect((lane_w - dw) // 2,
                                  (lane_h - dh) // 2, dw, dh), img)
            else:
                strip_ar = lane_w / float(lane_h)
                src_ar = pw / float(ph)
                if src_ar > strip_ar:
                    sw = max(1, int(ph * strip_ar))
                    src = QRect((pw - sw) // 2, 0, sw, ph)
                else:
                    sh = max(1, int(pw / strip_ar))
                    src = QRect(0, (ph - sh) // 2, pw, sh)
                p.drawImage(QRect(0, 0, lane_w, lane_h),
                            img, src)
        finally:
            p.end()
        self.stats_convert_ms.append((time.perf_counter() - t0) * 1000)
        if len(self.stats_convert_ms) > 240:
            del self.stats_convert_ms[:120]
        return True

    @Slot()
    def _tick(self):
        if self._ticking:
            return  # wake durante o tick: mailbox guarda o mais novo
        with self._lock:
            frames = self._mailbox[:]
            self._mailbox = [None, None]
            dirty = self._dirty or any(f is not None for f in frames)
            self._dirty = False
        if not dirty:
            return  # nada novo: custo zero (pausado/desligado)
        _now = time.time()
        _pace = self._pace_dt()
        with self._lock:
            # próximo deadline na grade; atrasou >1 frame: reancora
            # (nunca rajada de recuperação, que vira picotado)
            if not self._deadline or _now > self._deadline + _pace:
                self._deadline = _now + _pace
            else:
                self._deadline += _pace
        self._ticking = True
        try:
            self._tick_inner(frames)
        finally:
            self._ticking = False
        # frame chegou durante a conversão: processa já (sem timer)
        with self._lock:
            again = self._dirty or any(
                f is not None for f in self._mailbox)
        if again:
            self._wake.emit()

    def _tick_inner(self, frames):
        t0 = time.perf_counter()
        for i, frame in enumerate(frames):
            if frame is not None:
                self._last_frame[i] = frame
                try:
                    if self._convert_lane(i, frame):
                        self._tile_dirty[i] = True
                        self._tile_ver[i] += 1
                except Exception:
                    pass
        # compõe o canvas 1278x720 (rotação tripla de buffers)
        while len(self._canvas_pool) < 3:
            c = QImage(self._canvas_w, self._canvas_h,
                       QImage.Format_RGB32)
            c.setDevicePixelRatio(1.0)
            self._canvas_pool.append(c)
            self._canvas_ver.append([-1, -1, -1])
        self._canvas_idx = (self._canvas_idx + 1) % 3
        canvas = self._canvas_pool[self._canvas_idx]
        drawn_ver = self._canvas_ver[self._canvas_idx]
        p = QPainter(canvas)
        try:
            p.setRenderHint(QPainter.SmoothPixmapTransform, False)
            # v1.7.0: compõe na ordem escolhida, só as verticais
            # ligadas, cada uma na sua largura (426/639/1278)
            with self._lock:
                order = list(self._order)
                visible = list(self._visible)
                widths = list(self._space_w)
            x = 0
            shown = [sp for sp in order if visible[sp]]
            for pos, sp in enumerate(shown):
                wdt = widths[sp]
                if pos == len(shown) - 1:
                    wdt = self._canvas_w - x  # fecha exato no canvas
                dest = QRect(x, 0, wdt, self._canvas_h)
                # v1.7.3: só redesenha a vertical cuja versão mudou
                # neste buffer (foto estática/vídeo pausado = zero)
                if drawn_ver[sp] != self._tile_ver[sp]:
                    tile = self._tiles[sp]
                    if tile is not None and not tile.isNull():
                        p.drawImage(dest, tile)
                    else:
                        p.fillRect(dest, QColor(8, 10, 16))
                    drawn_ver[sp] = self._tile_ver[sp]
                if pos > 0:
                    p.fillRect(QRect(x - 1, 0, 2, self._canvas_h),
                               QColor(0, 0, 0, 160))
                x += wdt
        finally:
            p.end()
        self.stats_compose_ms.append((time.perf_counter() - t0) * 1000)
        if len(self.stats_compose_ms) > 240:
            del self.stats_compose_ms[:120]
        _pt = time.time()
        if self._last_present_t and (_pt - self._last_present_t) < 0.12:
            # gaps de pausa/troca não são ritmo de reprodução
            self.stats_present_ms.append((_pt - self._last_present_t) * 1000)
            if len(self.stats_present_ms) > 240:
                del self.stats_present_ms[:120]
        self._last_present_t = _pt
        self.stats_out_t.append(_pt)
        if len(self.stats_out_t) > 240:
            del self.stats_out_t[:120]
        try:
            self.frame_ready.emit(canvas, list(self._tiles),
                                  list(self._lane_gen))
        except Exception:
            pass


class _CapFrameEngine(QObject):
    """MOTOR de frames da captura (v1.6.2): fundo (slot 1) e vídeo
    sobre/fila do botão "+ Vídeos" (slot 2).

    Mesmo desenho do motor do mosaico: o callback do QVideoSink
    (DirectConnection, thread do backend) só guarda o frame mais
    novo numa mailbox de 1 lugar por slot — nada enfileira — e a
    conversão (toImage em resolução cheia + escala) roda nesta
    thread, nunca na interface. Teto de fps e de largura conforme
    o peso da fonte: normal ~30 fps/1600px, >1080p ~20 fps/1280px,
    4K ~15 fps/1280px; o excesso é pulado ANTES de converter.
    """

    frame_ready = Signal(int, object, int, int, int)  # slot,img,gen,sw,sh
    _wake = Signal()  # v1.7.3: submit acorda o motor na hora
    SLOTS = (0, 1, 2)  # v1.7.2: 0=câmera, 1=fundo, 2=vídeo sobre/fila

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()
        self._mailbox = {k: None for k in self.SLOTS}
        self._last_accept_t = {k: 0.0 for k in self.SLOTS}
        self._next_due = {k: (1.0, 0.0) for k in self.SLOTS}
        self._ticking = False
        self._wake.connect(self._on_wake,
                           Qt.ConnectionType.QueuedConnection)
        # v1.7.4 pacing igual ao mosaico: câmera/fundo/vídeo-sobre
        # apresentam juntos no ritmo da fonte, sem 3 acordadas
        # fora de fase por frame
        self._deadline = 0.0
        self._period = {k: 0.0 for k in self.SLOTS}
        self._last_submit_t = {k: 0.0 for k in self.SLOTS}
        self.stats_present_ms = []
        self._last_present_t = 0.0
        self._buf_caches = {k: {} for k in self.SLOTS}
        self._max_w = CAP_FRAME_MAX_W      # modo produção adaptativo
        self._heavy_max_w = CAP_FRAME_HEAVY_MAX_W
        self.stats_out_t = {k: [] for k in self.SLOTS}
        self._gen = {k: 0 for k in self.SLOTS}
        self._dirty = False
        self._timer = None
        self.stats_convert_ms = []
        self.stats_frames_in = {k: 0 for k in self.SLOTS}
        self.stats_frames_dropped = {k: 0 for k in self.SLOTS}
        self.source_size = {k: (0, 0) for k in self.SLOTS}

    def submit_frame(self, slot, frame):
        """Thread do backend: guarda o frame mais novo; custo ~µs."""
        try:
            if frame is None or not frame.isValid():
                return False
            try:
                sz = frame.size()
                sw, sh = int(sz.width()), int(sz.height())
            except Exception:
                sw = sh = 0
            # teto por PIXELS TOTAIS (vertical pesa igual), v1.7.3
            # alinhado à fonte: <=1080p 30fps, <=1440p 25, 4K 20
            px = sw * sh
            if px > 4_000_000:
                min_dt = 0.050
            elif px > 2_200_000:
                min_dt = 0.040
            else:
                min_dt = CAP_FRAME_MIN_DT
            now = time.time()
            with self._lock:
                ok, due = _cadence_accept(
                    now, self._next_due[slot], min_dt)
                self._next_due[slot] = due
                if not ok:
                    self.stats_frames_dropped[slot] += 1
                    return False
                if self._last_submit_t[slot] > 0:
                    _dt = now - self._last_submit_t[slot]
                    if 0.010 <= _dt <= 0.120:
                        self._period[slot] = (
                            _dt if not self._period[slot]
                            else self._period[slot] * 0.8 + _dt * 0.2)
                self._last_submit_t[slot] = now
                self._last_accept_t[slot] = now
                if self._mailbox[slot] is not None:
                    self.stats_frames_dropped[slot] += 1
                self._mailbox[slot] = frame
                self._dirty = True
                self.stats_frames_in[slot] += 1
                if sw and sh:
                    self.source_size[slot] = (sw, sh)
            self._wake.emit()
            return True
        except Exception:
            return False

    def bump_gen(self, slot):
        """Troca/remoção: frame do vídeo anterior não vaza."""
        with self._lock:
            self._gen[slot] += 1
            self._mailbox[slot] = None
            self._last_accept_t[slot] = 0.0
            self._next_due[slot] = (1.0, 0.0)
            self.source_size[slot] = (0, 0)
            self._deadline = 0.0
            return self._gen[slot]

    def set_scale(self, scale):
        """Modo produção adaptativo: teto de largura da captura."""
        scale = max(0.4, min(1.0, float(scale or 1.0)))
        self._max_w = max(640, int(CAP_FRAME_MAX_W * scale))
        self._heavy_max_w = max(512, int(CAP_FRAME_HEAVY_MAX_W * scale))
        return self._max_w

    @Slot()
    def start(self):
        if self._timer is None:
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.setTimerType(Qt.TimerType.PreciseTimer)
            self._timer.timeout.connect(self._on_wake)
            self._safety = QTimer(self)
            self._safety.setInterval(250)
            self._safety.timeout.connect(self._on_wake)
            self._safety.start()

    @Slot()
    def stop(self):
        try:
            if self._timer is not None:
                self._timer.stop()
            if getattr(self, "_safety", None) is not None:
                self._safety.stop()
        except Exception:
            pass

    def _pace_dt(self):
        now = time.time()
        periods = [self._period[k] for k in self.SLOTS
                   if self._period[k] and now - self._last_submit_t[k] < 0.3]
        if not periods:
            return 1.0 / 30.0
        return max(0.031, min(0.050, max(periods)))

    @Slot()
    def _on_wake(self):
        if self._ticking:
            return
        with self._lock:
            has = self._dirty
            deadline = self._deadline
        if not has:
            return
        now = time.time()
        if deadline and now < deadline - 0.002:
            if self._timer is None:
                self.start()
            if self._timer is not None:
                self._timer.start(max(1, int((deadline - now) * 1000)))
            return
        self._tick()

    @Slot()
    def _tick(self):
        if self._ticking:
            return
        with self._lock:
            if not self._dirty:
                return
            frames = dict(self._mailbox)
            gens = dict(self._gen)
            self._mailbox = {k: None for k in self.SLOTS}
            self._dirty = False
        _now = time.time()
        _pace = self._pace_dt()
        with self._lock:
            if not self._deadline or _now > self._deadline + _pace:
                self._deadline = _now + _pace
            else:
                self._deadline += _pace
        self._ticking = True
        try:
            self._tick_inner(frames, gens)
        finally:
            self._ticking = False
        with self._lock:
            again = self._dirty
        if again:
            self._wake.emit()

    def _tick_inner(self, frames, gens):
        for slot, frame in frames.items():
            if frame is None:
                continue
            t0 = time.perf_counter()
            try:
                disp_w, disp_h, _rot = _mosaic_display_size(frame)
                sw, sh = disp_w, disp_h
                heavy = (sw * sh) > 2_200_000
                max_w = (self._heavy_max_w if heavy else self._max_w)
                max_h = int(max_w * 9 / 16) if sw >= sh else 900
                # v1.7.2: reduz os PLANOS YUV direto ao tamanho
                # final (como o mosaico) — sem toImage() do frame
                # inteiro, que era o peso da câmera/vídeo da
                # captura. Formato não suportado cai no caminho
                # antigo (toImage + escala), ainda fora da GUI.
                img = _mosaic_convert_frame_planes(
                    frame, "box", max_w, max_h,
                    buf_cache=self._buf_caches[slot])
                if img is None or img.isNull():
                    img = frame.toImage()
                    if img is None or img.isNull():
                        continue
                    sw, sh = img.width(), img.height()
                    if sw > max_w:
                        img = img.scaledToWidth(
                            max_w, Qt.FastTransformation)
                if img.format() not in (
                        QImage.Format_RGB32, QImage.Format_ARGB32,
                        QImage.Format_RGB888,
                        QImage.Format_ARGB32_Premultiplied):
                    img = img.convertToFormat(QImage.Format_RGB32)
                self.stats_convert_ms.append(
                    (time.perf_counter() - t0) * 1000)
                if len(self.stats_convert_ms) > 240:
                    del self.stats_convert_ms[:120]
                _pt = time.time()
                if (self._last_present_t
                        and (_pt - self._last_present_t) < 0.12):
                    self.stats_present_ms.append(
                        (_pt - self._last_present_t) * 1000)
                    if len(self.stats_present_ms) > 240:
                        del self.stats_present_ms[:120]
                self._last_present_t = _pt
                out = self.stats_out_t[slot]
                out.append(_pt)
                if len(out) > 240:
                    del out[:120]
                self.frame_ready.emit(slot, img, gens[slot], sw, sh)
            except Exception:
                pass


def _camera_format_score(w, h, fps, fmt_name=""):
    """Nota de um formato de câmera p/ o Monitor B (v1.7.3).

    Alvo: até 1920x1080 a ~30 fps em formato YUV leve. O padrão do
    driver pode ser 4K/60 ou MJPEG: decodifica/converte o dobro
    p/ o motor descartar metade dos frames — lentidão na captura.
    Maior nota = melhor.
    """
    w, h = int(w or 0), int(h or 0)
    fps = float(fps or 0)
    if w < 320 or h < 240:
        return -1e9
    px = w * h
    score = 0.0
    # resolução: prefere a maior até 1080p; acima disso penaliza forte
    if px <= 1920 * 1080:
        score += px / 10000.0
    else:
        score += 207.0 - (px - 1920 * 1080) / 20000.0
    # fps: perto de 30 é o ideal (telão/PVW a 30); 60 custa o dobro
    if fps <= 0:
        score -= 40
    else:
        score -= abs(fps - 30.0) * 2.0
        if fps < 24:
            score -= 60
    name = str(fmt_name or "").upper()
    if "NV12" in name or "YUV420" in name:
        score += 30
    elif "YUYV" in name or "UYVY" in name:
        score += 22
    elif "MJPEG" in name or "JPEG" in name:
        score -= 25   # decodificação JPEG por frame na CPU
    elif "RGB" in name or "BGR" in name:
        score += 5
    return score


class CaptureStage:
    """Estado da cena de captura 1920×1080 (câmera, fundo, overlays)."""

    def __init__(self):
        self.bg_color = QColor(0, 0, 0)
        self.bg_kind = "color"          # color | image | video | gif | slideshow
        self.bg_path = None
        self.bg_playing = False
        self.bg_pos = (0.5, 0.5)
        self.bg_scale = 1.0
        self.image = None               # QPixmap fundo
        self.image2 = None              # QPixmap mídia 2
        self.show_image = True
        self.show_image2 = True
        self.video_frame = None         # QImage fundo vídeo
        self.video_frame2 = None
        self.camera_on = False
        self.camera_frame = None        # QImage
        self.show_camera = True
        self.cam_shape = "full"         # full | circle | square | vertical
        self.bg_shape = "full"          # formato do vídeo/imagem de fundo
        self.vid2_shape = "full"        # formato do vídeo/imagem sobre
        self.media_pos = (0.78, 0.72)
        self.media_scale = 0.42
        self.vid2_pos = (0.80, 0.75)
        self.vid2_scale = 0.40
        self.vid2_path = None
        self.vid2_playing = False
        self.overlay_crono = True
        self.overlay_clock = True
        # slideshow
        self.slide_paths = []
        self.slide_index = 0
        self.slide_interval = 5
        self.slide_running = False
        self.slide_frame = None
        self.slide_prev = None
        self.slide_fade = True
        self.slide_fade_ms = 600
        self.slide_fading = False
        self.slide_cache = {}
        # --- v1.6.0/v1.6.1: MOSAICO (independente do resto) ---
        # Ligado: 3 espaços verticais lado a lado ocupam a cena do
        # Monitor B (e a saída da captura): Vídeo 1 | Vídeo 2 |
        # foto/fundo+texto; overlays continuam por cima.
        # Desligado: nada muda no comportamento atual da captura.
        self.mosaic_on = False
        self.mosaic_paths = [None, None]
        self.mosaic_frames = [None, None]   # tile QImage por vídeo
        self.mosaic_errors = ["", ""]
        self.mosaic_playing = [False, False]
        self.mosaic_canvas = None   # canvas 1278x720 do motor
        self.mosaic_heavy = [False, False]  # fonte >1080p (aviso)
        self.mosaic_fit = "crop"    # crop = preencher cortando | fit = inteiro
        self.mosaic_loop = True
        # v1.6.4: volume/mudo INDEPENDENTE por vídeo do mosaico —
        # cada um nasce MUTADO; subir um não desmuta o outro.
        # (mosaic_volume/mosaic_muted antigos migram para as listas
        # em _mosaic_normalize_state.)
        self.mosaic_volumes = [80, 80]       # 0..100 por faixa
        self.mosaic_muteds = [True, True]    # nasce MUTADO por faixa
        # --- v1.6.1: 3º espaço (foto/fundo + texto dinâmico) ---
        # Tile estático cacheado: base (fundo+foto) e final (+texto)
        # renderizados 1x por mudança, nunca por frame.
        self.mosaic_panel_path = None        # arquivo da foto
        self.mosaic_panel_image = None       # QImage (reduzida ao carregar)
        self.mosaic_panel_bg = QColor(16, 24, 48)      # fundo do espaço
        self.mosaic_panel_text = ""          # texto dinâmico
        self.mosaic_panel_text_color = QColor(255, 255, 255)
        self.mosaic_panel_font = 54          # px no canvas 1278x720
        self.mosaic_panel_align = "middle"   # top | middle | bottom
        self.mosaic_panel_fit = "crop"       # crop | fit (foto)
        self.mosaic_panel_base = None        # tile cache fundo+foto
        self.mosaic_panel_tile = None        # tile cache final (+texto)
        self.mosaic_panel_error = ""
        self.mosaic_panel_base_renders = 0   # medições/testes do cache
        self.mosaic_panel_text_renders = 0
        # --- v1.7.0: fila por insert, posição e ligar/desligar ---
        # Cada insert de vídeo tem SUA fila: 1 vídeo em loop ou
        # vários em sequência (com loop da fila ou uma vez só).
        self.mosaic_queues = [[], []]        # caminhos por insert
        self.mosaic_queue_index = [0, 0]     # item atual da fila
        self.mosaic_queue_modes = ["one", "one"]  # one|queue_loop|queue_once
        # ordem das 3 verticais na tela (0/1 vídeos, 2 foto) e
        # quais estão ligadas: desligar 1 deixa 2 dividindo a
        # tela; desligar 2 deixa 1 em tela cheia.
        self.mosaic_order = [0, 1, 2]
        self.mosaic_visible = [True, True, True]
        self.mosaic_space_w = [MOSAIC_LANE_W] * MOSAIC_SPACES
        # vertical de foto: várias fotos passando (1-10 s) ou 1
        # estática; texto/fundo continuam por cima/atrás.
        self.mosaic_panel_paths = []         # fotos da sequência
        self.mosaic_panel_index = 0
        self.mosaic_panel_interval = 5       # segundos (1..10)
        self.mosaic_panel_playing = True     # passa sozinha se >1
        # fila de vídeo sobre
        self.vid_queue = []
        self.vid_queue_index = 0
        self.vid_queue_mode = "one"     # one | seq | loop


# ---------------------------------------------------------------------------
# v1.8.0: MOTOR GPU do Monitor B (OpenGL 3.3, estilo vMix/OBS)
# ---------------------------------------------------------------------------
# PVW e telão ganham uma superfície OpenGL filha (por cima do widget
# atual, transparente ao mouse): os planos YUV do QVideoSink viram
# texturas e o shader faz conversão de cor, crop/fit, rotação de
# celular, formas (círculo/quadrado/vertical) e a composição das
# camadas. Sem conversão YUV->RGB, sem escala e sem composto QImage
# na CPU; sem queda adaptativa de resolução. O mesmo motor usa a
# placa que estiver na máquina (Iris Xe integrada ou RTX dedicada).
# O motor CPU anterior continua inteiro como reserva automática:
# qualquer falha de contexto/shader/apresentação/luminância esconde
# a superfície GPU e o caminho antigo assume na hora.

def _gpu_env_override():
    """A_MEDIA_GPU=0 força CPU; =1 força tentar GPU; None = padrão."""
    try:
        v = str(os.environ.get("A_MEDIA_GPU", "") or "").strip().lower()
    except Exception:
        return None
    if v in ("0", "off", "no", "false", "cpu"):
        return False
    if v in ("1", "on", "yes", "true", "gpu"):
        return True
    return None


def _gpu_default_enabled():
    """Padrão: GPU no Windows e no Mac (v1.8.1, pedido do Alan);
    Linux segue CPU. OpenGL 3.3 core roda no macOS (depreciado,
    mas presente) e a reserva CPU automática cobre qualquer falha."""
    ov = _gpu_env_override()
    if ov is not None:
        return bool(ov and GPU_WIDGET_OK)
    return bool(GPU_WIDGET_OK
                and sys.platform in ("win32", "darwin"))


def _gpu_yuv_rows(space_name, range_name, w, h):
    """Matriz YUV->RGB (linhas) + offset, BT.601/709/2020, faixa
    limitada/cheia. rgb = rows · (yuv - offset)."""
    name = str(space_name or "").lower()
    if "2020" in name:
        kr, kb = 0.2627, 0.0593
    elif "601" in name:
        kr, kb = 0.299, 0.114
    elif "709" in name:
        kr, kb = 0.2126, 0.0722
    else:  # sem metadado: HD=709, SD=601 (prática dos players)
        kr, kb = (0.2126, 0.0722) if max(w, h) >= 1280 else (0.299, 0.114)
    full = "full" in str(range_name or "").lower()
    sy = 1.0 if full else 255.0 / 219.0
    sc = 1.0 if full else 255.0 / 224.0
    oy = 0.0 if full else 16.0 / 255.0
    oc = 128.0 / 255.0
    kg = 1.0 - kr - kb
    r_cr = 2.0 * (1.0 - kr)
    b_cb = 2.0 * (1.0 - kb)
    g_cb = -2.0 * (1.0 - kb) * kb / kg
    g_cr = -2.0 * (1.0 - kr) * kr / kg
    rows = (
        (sy, 0.0, sc * r_cr),
        (sy, sc * g_cb, sc * g_cr),
        (sy, sc * b_cb, 0.0),
    )
    return rows, (oy, oc, oc)


# modo shader -> planos: (sub_x, sub_y, bytes/componente, componentes)
_GPU_PLANE_TABLE = {
    "Format_NV12": (1, [(1, 1, 1, 1), (2, 2, 1, 2)]),
    "Format_NV21": (1, [(1, 1, 1, 1), (2, 2, 1, 2)]),  # UV trocado
    "Format_YUV420P": (2, [(1, 1, 1, 1), (2, 2, 1, 1), (2, 2, 1, 1)]),
    "Format_YV12": (2, [(1, 1, 1, 1), (2, 2, 1, 1), (2, 2, 1, 1)]),
    "Format_YUV422P": (2, [(1, 1, 1, 1), (2, 1, 1, 1), (2, 1, 1, 1)]),
    "Format_P010": (1, [(1, 1, 2, 1), (2, 2, 2, 2)]),
    "Format_P016": (1, [(1, 1, 2, 1), (2, 2, 2, 2)]),
    "Format_YUV420P10": (2, [(1, 1, 2, 1), (2, 2, 2, 1), (2, 2, 2, 1)]),
    "Format_YUYV": (3, [(2, 1, 1, 4)]),   # texel RGBA = Y0 U Y1 V
    "Format_UYVY": (4, [(2, 1, 1, 4)]),   # texel RGBA = U Y0 V Y1
    "Format_AYUV": (6, [(1, 1, 1, 4)]),   # texel RGBA = A Y U V
    "Format_AYUV_Premultiplied": (6, [(1, 1, 1, 4)]),
    "Format_Y8": (5, [(1, 1, 1, 1)]),
    "Format_Y16": (5, [(1, 1, 2, 1)]),
    # RGB empacotado (AVFoundation no Mac entrega BGRA/ARGB com
    # frequência): modo 0, plano único RGBA; swap_rb corrige a
    # ordem dos canais no shader, sem toImage() por frame.
    "Format_RGBA8888": (0, [(1, 1, 1, 4)]),
    "Format_RGBX8888": (0, [(1, 1, 1, 4)]),
    "Format_ABGR8888": (0, [(1, 1, 1, 4)]),
    "Format_XBGR8888": (0, [(1, 1, 1, 4)]),
    "Format_BGRA8888": (0, [(1, 1, 1, 4)]),
    "Format_BGRA8888_Premultiplied": (0, [(1, 1, 1, 4)]),
    "Format_BGRX8888": (0, [(1, 1, 1, 4)]),
    "Format_ARGB8888": (0, [(1, 1, 1, 4)]),
    "Format_ARGB8888_Premultiplied": (0, [(1, 1, 1, 4)]),
    "Format_XRGB8888": (0, [(1, 1, 1, 4)]),
}

# formatos cujos bytes são B,G,R,A (textura RGBA lê R/B trocados)
_GPU_SWAP_RB = {
    "Format_BGRA8888", "Format_BGRA8888_Premultiplied",
    "Format_BGRX8888", "Format_ARGB8888",
    "Format_ARGB8888_Premultiplied", "Format_XRGB8888",
}


def _gpu_frame_descriptor(frame):
    """Descreve o frame p/ upload GPU (sem tocar em OpenGL).

    Retorna dict ou None (formato sem caminho GPU -> o chamador usa
    frame.toImage() como camada de imagem, ainda composto na GPU).
    """
    try:
        if frame is None or not frame.isValid():
            return None
        fmt = frame.surfaceFormat()
        name = str(fmt.pixelFormat()).split(".")[-1]
        entry = _GPU_PLANE_TABLE.get(name)
        if entry is None:
            return None
        mode, specs = entry
        if int(frame.planeCount()) != len(specs):
            return None
        w = int(frame.size().width())
        h = int(frame.size().height())
        if w < 2 or h < 2:
            return None
        disp_w, disp_h, rot = _mosaic_display_size(frame)
        try:
            mirrored = bool(fmt.isMirrored())
        except Exception:
            mirrored = False
        try:
            bottom_up = str(fmt.scanLineDirection()).endswith("BottomToTop")
        except Exception:
            bottom_up = False
        vp = fmt.viewport()
        viewport = (int(vp.x()), int(vp.y()),
                    int(vp.width()), int(vp.height()))
        if viewport[2] < 2 or viewport[3] < 2:
            viewport = (0, 0, w, h)
        planes = []
        for (sx, sy, unit, comp) in specs:
            pw = max(1, (w + sx - 1) // sx)
            ph = max(1, (h + sy - 1) // sy)
            planes.append({
                "w": pw, "h": ph, "unit": unit, "comp": comp,
                "row_bytes": pw * unit * comp,
            })
        try:
            space = str(fmt.yCbCrColorSpace())
        except Exception:
            space = ""
        try:
            rng = str(fmt.colorRange())
        except Exception:
            rng = ""
        rows, offset = _gpu_yuv_rows(space, rng, disp_w, disp_h)
        # 10-bit guardado nos bits baixos (YUV420P10) precisa de
        # escala; P010/P016 guardam nos bits altos (já ~normalizado)
        yuv_scale = 64.0 if name == "Format_YUV420P10" else 1.0
        return {
            "mode": mode, "name": name, "w": w, "h": h,
            "disp_w": disp_w, "disp_h": disp_h, "rot": rot,
            "mirrored": mirrored, "bottom_up": bottom_up,
            "viewport": viewport, "planes": planes,
            "rows": rows, "offset": offset, "yuv_scale": yuv_scale,
            "swap_uv": name in ("Format_NV21", "Format_YV12"),
            "swap_rb": name in _GPU_SWAP_RB,
        }
    except Exception:
        return None


def _gpu_uv_vectors(desc, dest_w, dest_h, fit="crop", src_rect=None):
    """UV afim: unit (0..1 no destino) -> UV da textura guardada.

    Devolve (origem, vetor_x, vetor_y). Trata crop central (cover),
    fit (inteiro; o retângulo de destino já vem letterboxed),
    recorte de origem (formas), rotação de celular, espelho e
    viewport do frame.
    """
    disp_w = max(1, int(desc["disp_w"]))
    disp_h = max(1, int(desc["disp_h"]))
    if src_rect is not None:
        sx, sy, sw, sh = src_rect
        base = (sx / float(disp_w), sy / float(disp_h),
                sw / float(disp_w), sh / float(disp_h))
        eff_w, eff_h = max(1.0, float(sw)), max(1.0, float(sh))
    else:
        base = (0.0, 0.0, 1.0, 1.0)
        eff_w, eff_h = float(disp_w), float(disp_h)
    # janela visível dentro do recorte (crop = cover)
    vx, vy, vw, vh = 0.0, 0.0, 1.0, 1.0
    if fit == "crop" and dest_w > 0 and dest_h > 0:
        src_ar = eff_w / eff_h
        dest_ar = dest_w / float(dest_h)
        if src_ar > dest_ar:
            vw = dest_ar / src_ar
            vx = (1.0 - vw) / 2.0
        elif src_ar < dest_ar:
            vh = src_ar / dest_ar
            vy = (1.0 - vh) / 2.0
    rot = int(desc.get("rot") or 0)
    mirrored = bool(desc.get("mirrored"))
    bottom_up = bool(desc.get("bottom_up"))
    vp = desc.get("viewport") or (0, 0, desc["w"], desc["h"])
    fw = max(1, int(desc["w"]))
    fh = max(1, int(desc["h"]))

    def _map(ux, uy):
        # unit -> UV exibida
        du = base[0] + (vx + ux * vw) * base[2]
        dv = base[1] + (vy + uy * vh) * base[3]
        if mirrored:
            du = 1.0 - du
        # exibida -> guardada (rotação = girar guardada p/ exibir)
        if rot == 90:
            su, sv = dv, 1.0 - du
        elif rot == 180:
            su, sv = 1.0 - du, 1.0 - dv
        elif rot == 270:
            su, sv = 1.0 - dv, du
        else:
            su, sv = du, dv
        if bottom_up:
            sv = 1.0 - sv
        # viewport dentro do frame guardado
        su = (vp[0] + su * vp[2]) / float(fw)
        sv = (vp[1] + sv * vp[3]) / float(fh)
        return (su, sv)

    o = _map(0.0, 0.0)
    px = _map(1.0, 0.0)
    py = _map(0.0, 1.0)
    return o, (px[0] - o[0], px[1] - o[1]), (py[0] - o[0], py[1] - o[1])


def _gpu_sample_luminance(frame):
    """Luminância média amostrada do plano Y (0..255) ou None.

    Barato e esparso: serve ao watchdog anti-preto (fonte clara +
    tela preta = GPU quebrada)."""
    try:
        if frame is None or not frame.isValid():
            return None
        if not frame.map(QVideoFrame.MapMode.ReadOnly):
            return None
        try:
            mv = memoryview(frame.bits(0))
            if len(mv) < 16:
                return None
            step = max(1, len(mv) // 4096)
            sample = bytes(mv[::step])
            if not sample:
                return None
            name = str(frame.surfaceFormat().pixelFormat())
            if "P010" in name or "P016" in name or "420P10" in name \
                    or "Y16" in name:
                # amostras de 16 bits: byte alto manda
                hi = sample[1::2]
                if not hi:
                    return None
                return sum(hi) / float(len(hi))
            return sum(sample) / float(len(sample))
        finally:
            frame.unmap()
    except Exception:
        return None


class _GpuFrameHub:
    """Caixa de correio de 1 frame por fonte (thread do backend
    escreve, GUI lê). Sem fila: frame atrasado é substituído."""

    def __init__(self):
        self._lock = threading.Lock()
        self._src = {}
        self.total_seq = 0

    def submit(self, name, frame, gen=0):
        now = time.time()
        with self._lock:
            cur = self._src.get(name) or {}
            seq = int(cur.get("seq") or 0) + 1
            lum = cur.get("lum")
            # luminância amostrada ~1x/s por fonte (watchdog)
            if now - float(cur.get("lum_t") or 0.0) > 1.0:
                lum = _gpu_sample_luminance(frame)
                lum_t = now
            else:
                lum_t = float(cur.get("lum_t") or 0.0)
            self._src[name] = {
                "frame": frame, "seq": seq, "gen": gen, "t": now,
                "lum": lum, "lum_t": lum_t,
                "arrivals": (list(cur.get("arrivals") or []) + [now])[-90:],
            }
            self.total_seq += 1
            return seq

    def get(self, name):
        with self._lock:
            cur = self._src.get(name)
            return dict(cur) if cur else None

    def clear(self, name):
        with self._lock:
            self._src.pop(name, None)

    def clear_all(self):
        with self._lock:
            self._src.clear()

    def expected_luminance(self, names):
        vals = []
        with self._lock:
            for n in names:
                cur = self._src.get(n)
                if cur and cur.get("lum") is not None \
                        and time.time() - float(cur.get("t") or 0) < 3.0:
                    vals.append(float(cur["lum"]))
        return max(vals) if vals else None

    def arrival_fps(self, name):
        with self._lock:
            cur = self._src.get(name)
            arr = list(cur.get("arrivals") or []) if cur else []
        now = time.time()
        recent = [t for t in arr if now - t <= 2.0]
        return len(recent) / 2.0


_GPU_VERTEX = """
#version 330 core
uniform vec4 u_rect;          // x0,y0,largura,altura em NDC
uniform vec2 u_uv_origin;
uniform vec2 u_uv_x;
uniform vec2 u_uv_y;
out vec2 v_unit;
out vec2 v_uv;
void main() {
    vec2 p = vec2(float((gl_VertexID << 1) & 2),
                  float(gl_VertexID & 2));
    v_unit = p;
    v_uv = u_uv_origin + p.x * u_uv_x + p.y * u_uv_y;
    gl_Position = vec4(u_rect.xy + p * u_rect.zw, 0.0, 1.0);
}
"""

_GPU_FRAGMENT = """
#version 330 core
uniform sampler2D u_tex0;
uniform sampler2D u_tex1;
uniform sampler2D u_tex2;
uniform int u_mode;      // 0 RGBA 1 NV12/21 2 planar 3 YUYV 4 UYVY
                         // 5 cinza 6 AYUV 7 cor sólida
uniform int u_shape;     // 0 retângulo 1 círculo 2 borda (quad/vert)
uniform vec2 u_dest_px;
uniform vec2 u_src_px;
uniform float u_alpha;
uniform float u_yuv_scale;
uniform int u_swap_uv;
uniform int u_swap_rb;
uniform vec3 u_row0;
uniform vec3 u_row1;
uniform vec3 u_row2;
uniform vec3 u_offset;
uniform vec4 u_color;
in vec2 v_unit;
in vec2 v_uv;
out vec4 frag;
void main() {
    if (u_shape == 1) {
        float r = length(v_unit - vec2(0.5)) * 2.0;
        if (r > 1.0) discard;
        if (r > 0.965) {
            frag = vec4(vec3(0.85), 0.85) * u_alpha;
            return;
        }
    }
    vec4 rgba = vec4(0.0);
    if (u_mode == 7) {
        rgba = u_color;
    } else if (u_mode == 0) {
        rgba = texture(u_tex0, v_uv);
        if (u_swap_rb == 1) rgba = vec4(rgba.b, rgba.g, rgba.r, rgba.a);
    } else {
        vec3 yuv;
        if (u_mode == 1) {
            float y = texture(u_tex0, v_uv).r;
            vec2 uv = texture(u_tex1, v_uv).rg;
            if (u_swap_uv == 1) uv = uv.gr;
            yuv = vec3(y, uv);
        } else if (u_mode == 2) {
            float y = texture(u_tex0, v_uv).r;
            float u = texture(u_tex1, v_uv).r;
            float v = texture(u_tex2, v_uv).r;
            if (u_swap_uv == 1) { float t = u; u = v; v = t; }
            yuv = vec3(y, u, v);
        } else if (u_mode == 3 || u_mode == 4) {
            float px = floor(v_uv.x * u_src_px.x);
            float pair = floor(px * 0.5);
            vec2 puv = vec2((pair + 0.5) / max(1.0, u_src_px.x * 0.5),
                            v_uv.y);
            vec4 t = texture(u_tex0, puv);
            float odd = mod(px, 2.0);
            if (u_mode == 3) {          // Y0 U Y1 V
                yuv = vec3(odd < 0.5 ? t.r : t.b, t.g, t.a);
            } else {                    // U Y0 V Y1
                yuv = vec3(odd < 0.5 ? t.g : t.a, t.r, t.b);
            }
        } else if (u_mode == 6) {       // A Y U V
            vec4 t = texture(u_tex0, v_uv);
            yuv = t.gba;
            rgba = vec4(0.0, 0.0, 0.0, t.r);
        } else {                        // cinza
            float y = texture(u_tex0, v_uv).r;
            yuv = vec3(y, 0.5, 0.5);
        }
        yuv *= u_yuv_scale;
        vec3 d = yuv - u_offset;
        vec3 rgb = vec3(dot(u_row0, d), dot(u_row1, d),
                        dot(u_row2, d));
        float a = (u_mode == 6) ? rgba.a : 1.0;
        rgba = vec4(clamp(rgb, 0.0, 1.0) * a, a);
    }
    if (u_shape == 2) {
        vec2 edge = min(v_unit, vec2(1.0) - v_unit) * u_dest_px;
        if (min(edge.x, edge.y) < 2.0) {
            rgba = mix(rgba, vec4(vec3(0.4), 0.4), 0.55);
        }
    }
    frag = rgba * u_alpha;
}
"""


class _GpuSceneWidget(QOpenGLWidget):
    """Superfície GPU da cena do Monitor B (PVW ou telão).

    Filha do widget atual e transparente ao mouse: se a GPU falhar,
    ela se esconde e o desenho CPU de baixo assume sem buraco.
    """

    def __init__(self, owner, controller, kind, parent=None):
        super().__init__(parent if parent is not None else owner)
        self.owner = owner
        self.controller = controller
        self.kind = kind            # "pvw" | "output"
        self.ready = False
        self.failed = False
        self.fail_reason = ""
        self.present_times = []
        self.present_count = 0
        self._program = None
        self._vao = None
        self._textures = {}         # chave -> entrada
        self._tex_order = []
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.NoFocus)
        if QSurfaceFormat is not None:
            fmt = QSurfaceFormat()
            fmt.setVersion(3, 3)
            fmt.setProfile(QSurfaceFormat.CoreProfile)
            fmt.setSwapInterval(1)  # vsync: ritmo da tela, sem rasgar
            fmt.setAlphaBufferSize(8)
            self.setFormat(fmt)
        self.hide()

    # -- ciclo de vida GL -------------------------------------------------
    def initializeGL(self):
        # contexto (re)criado: programa/texturas do anterior não
        # valem mais (esconder/mostrar pode destruir o contexto)
        self._textures = {}
        self._tex_order = []
        self._program = None
        self._vao = None
        self.ready = False
        try:
            prog = QOpenGLShaderProgram(self)
            if not prog.addShaderFromSourceCode(
                    QOpenGLShader.Vertex, _GPU_VERTEX):
                raise RuntimeError("vertex shader: " + prog.log())
            if not prog.addShaderFromSourceCode(
                    QOpenGLShader.Fragment, _GPU_FRAGMENT):
                raise RuntimeError("fragment shader: " + prog.log())
            if not prog.link():
                raise RuntimeError("link: " + prog.log())
            self._program = prog
            # VAO próprio: o core profile do macOS é estrito e
            # recusa glDrawArrays sem VAO ligado (drivers Windows
            # aceitam o VAO padrão; no Mac a cena ficaria preta).
            if QOpenGLVertexArrayObject is not None:
                vao = QOpenGLVertexArrayObject(self)
                if vao.create():
                    self._vao = vao
            self.ready = True
            try:
                self.controller._gpu_widget_ready(self)
            except Exception:
                pass
        except Exception as e:
            self.failed = True
            self.fail_reason = str(e)
            try:
                QTimer.singleShot(
                    0, lambda: self.controller._gpu_fallback(
                        f"shader/contexto: {e}"))
            except Exception:
                pass

    def _gl(self):
        ctx = self.context()
        f = ctx.functions() if ctx is not None else None
        if f is not None:
            try:
                f.initializeOpenGLFunctions()
            except Exception:
                pass
        return f

    # -- texturas ---------------------------------------------------------
    def _make_texture(self, w, h, comp, unit, linear=True):
        tex = QOpenGLTexture(QOpenGLTexture.Target.Target2D)
        fmt = {(1, 1): QOpenGLTexture.TextureFormat.R8_UNorm,
               (2, 1): QOpenGLTexture.TextureFormat.RG8_UNorm,
               (4, 1): QOpenGLTexture.TextureFormat.RGBA8_UNorm,
               (1, 2): QOpenGLTexture.TextureFormat.R16_UNorm,
               (2, 2): QOpenGLTexture.TextureFormat.RG16_UNorm,
               (4, 2): QOpenGLTexture.TextureFormat.RGBA16_UNorm,
               }[(comp, unit)]
        tex.setFormat(fmt)
        tex.setSize(int(w), int(h))
        filt = (QOpenGLTexture.Filter.Linear if linear
                else QOpenGLTexture.Filter.Nearest)
        tex.setMinMagFilters(filt, filt)
        tex.setWrapMode(QOpenGLTexture.WrapMode.ClampToEdge)
        return tex

    def _upload_plane(self, entry, idx, plane, data, bpl, linear=True):
        """Sobe um plano p/ a textura idx da entrada (reutiliza)."""
        w, h = int(plane["w"]), int(plane["h"])
        comp, unit = int(plane["comp"]), int(plane["unit"])
        textures = entry.setdefault("textures", [])
        sizes = entry.setdefault("sizes", [])
        while len(textures) <= idx:
            textures.append(None)
            sizes.append(None)
        tex = textures[idx]
        key = (w, h, comp, unit)
        pf = {1: QOpenGLTexture.PixelFormat.Red,
              2: QOpenGLTexture.PixelFormat.RG,
              4: QOpenGLTexture.PixelFormat.RGBA}[comp]
        pt = (QOpenGLTexture.PixelType.UInt8 if unit == 1
              else QOpenGLTexture.PixelType.UInt16)
        row_len = max(w, int(bpl) // max(1, comp * unit))
        if tex is None or sizes[idx] != key:
            if tex is not None:
                try:
                    tex.destroy()
                except Exception:
                    pass
            tex = self._make_texture(w, h, comp, unit, linear=linear)
            opts = QOpenGLPixelTransferOptions()
            opts.setRowLength(row_len)
            opts.setAlignment(1)
            tex.setData(0, pf, pt, data, opts)
            textures[idx] = tex
            sizes[idx] = key
        else:
            # atualização no lugar: sem realocar a textura
            f = self._gl()
            tex.bind(0)
            gl_fmt = {1: 0x1903, 2: 0x8227, 4: 0x1908}[comp]  # R/RG/RGBA
            gl_type = 0x1401 if unit == 1 else 0x1403
            f.glPixelStorei(0x0CF2, row_len)   # UNPACK_ROW_LENGTH
            f.glPixelStorei(0x0CF5, 1)         # UNPACK_ALIGNMENT
            f.glTexSubImage2D(0x0DE1, 0, 0, 0, w, h,
                              gl_fmt, gl_type, data)
            f.glPixelStorei(0x0CF2, 0)
        return tex

    def _entry(self, key):
        entry = self._textures.get(key)
        if entry is None:
            entry = {"textures": [], "sizes": [], "seq": -1}
            self._textures[key] = entry
            self._tex_order.append(key)
            # poda imagens antigas (vídeos ficam: são poucas fontes)
            while len(self._tex_order) > 40:
                old = self._tex_order.pop(0)
                if isinstance(old, tuple) and old and old[0] == "vid":
                    self._tex_order.append(old)
                    break
                ent = self._textures.pop(old, None)
                if ent:
                    for t in ent.get("textures") or []:
                        if t is not None:
                            try:
                                t.destroy()
                            except Exception:
                                pass
        return entry

    def _video_textures(self, layer):
        """Texturas do frame atual da fonte (upload só se mudou)."""
        src = layer["source"]
        entry = self._entry(("vid", src["name"]))
        if entry.get("seq") == src["seq"] and entry.get("textures"):
            return entry
        frame = src["frame"]
        desc = _gpu_frame_descriptor(frame)
        if desc is None:
            # formato sem caminho direto: converte 1x e compõe na GPU
            img = frame.toImage()
            if img is None or img.isNull():
                return None
            return self._image_entry(("vid", src["name"]), img,
                                     seq=src["seq"])
        if not frame.map(QVideoFrame.MapMode.ReadOnly):
            return entry if entry.get("textures") else None
        try:
            linear = desc["mode"] not in (3, 4)
            for idx, plane in enumerate(desc["planes"]):
                bpl = int(frame.bytesPerLine(idx))
                mv = memoryview(frame.bits(idx))
                need = bpl * int(plane["h"])
                data = bytes(mv[:need])
                self._upload_plane(entry, idx, plane, data, bpl,
                                   linear=linear)
        finally:
            frame.unmap()
        entry["seq"] = src["seq"]
        entry["desc"] = desc
        # planos excedentes de um formato anterior somem
        n = len(desc["planes"])
        for t in (entry.get("textures") or [])[n:]:
            if t is not None:
                try:
                    t.destroy()
                except Exception:
                    pass
        entry["textures"] = (entry.get("textures") or [])[:n]
        entry["sizes"] = (entry.get("sizes") or [])[:n]
        return entry

    def _image_entry(self, key, img, seq=None):
        entry = self._entry(key)
        if entry.get("textures") and (
                (seq is not None and entry.get("seq") == seq)
                or (seq is None
                    and entry.get("img_key") == key)):
            return entry
        if img is None or img.isNull():
            return None
        if not isinstance(img, QImage):
            img = img.toImage()  # QPixmap (fundo/slideshow/gif)
            if img is None or img.isNull():
                return None
        rgba = img if img.format() == \
            QImage.Format_RGBA8888_Premultiplied else \
            img.convertToFormat(QImage.Format_RGBA8888_Premultiplied)
        w, h = rgba.width(), rgba.height()
        bpl = rgba.bytesPerLine()
        data = bytes(memoryview(rgba.bits())[:bpl * h])
        plane = {"w": w, "h": h, "comp": 4, "unit": 1}
        self._upload_plane(entry, 0, plane, data, bpl, linear=True)
        entry["textures"] = entry["textures"][:1]
        entry["sizes"] = entry["sizes"][:1]
        entry["seq"] = seq
        entry["img_key"] = key
        entry["desc"] = None
        return entry

    # -- desenho ----------------------------------------------------------
    def paintGL(self):
        if self.failed or self._program is None:
            return
        try:
            self._paint_scene()
        except Exception as e:
            self.failed = True
            self.fail_reason = str(e)
            try:
                QTimer.singleShot(
                    0, lambda: self.controller._gpu_fallback(
                        f"desenho GPU: {e}"))
            except Exception:
                pass

    def _paint_scene(self):
        c = self.controller
        f = self._gl()
        dpr = 1.0
        try:
            dpr = float(self.devicePixelRatioF() or 1.0)
        except Exception:
            pass
        f.glViewport(0, 0, max(1, int(self.width() * dpr)),
                     max(1, int(self.height() * dpr)))
        blackout = bool(getattr(self.owner, "_blackout", False)) \
            if self.kind == "output" else False
        f.glClearColor(0.0, 0.0, 0.0, 1.0)
        f.glClear(0x4000)  # COLOR_BUFFER_BIT
        if blackout:
            self._note_present()
            return
        layers = c._gpu_scene_layers()
        prog = self._program
        prog.bind()
        if self._vao is not None:
            self._vao.bind()
        try:
            f.glEnable(0x0BE2)                    # BLEND
            f.glBlendFunc(1, 0x0303)              # ONE, 1-SRC_ALPHA
            f.glDisable(0x0B71)                   # DEPTH_TEST
            for layer in layers:
                self._draw_layer(f, prog, layer)
        finally:
            if self._vao is not None:
                self._vao.release()
            prog.release()
        self._note_present()
        if self.kind == "pvw":
            self._paint_pvw_chrome()

    def _note_present(self):
        now = time.time()
        self.present_count += 1
        self.present_times.append(now)
        if len(self.present_times) > 240:
            del self.present_times[:120]

    def present_stats(self):
        now = time.time()
        recent = [t for t in self.present_times if now - t <= 2.0]
        fps = len(recent) / 2.0
        iv = [(b - a) * 1000.0 for a, b in
              zip(self.present_times[-90:], self.present_times[-89:])]
        iv = [v for v in iv if 0 < v < 1000]
        p95 = sorted(iv)[min(len(iv) - 1, int(0.95 * len(iv)))] \
            if iv else 0.0
        return fps, p95

    def _draw_layer(self, f, prog, layer):
        kind = layer.get("kind")
        x, y, w, h = layer["rect"]
        if w <= 0 or h <= 0:
            return
        # destino em NDC (canvas 1920x1080 -> -1..1, y invertido)
        nx = 2.0 * x / CANVAS_W - 1.0
        ny = 1.0 - 2.0 * (y + h) / CANVAS_H
        nw = 2.0 * w / CANVAS_W
        nh = 2.0 * h / CANVAS_H
        prog.setUniformValue("u_rect", nx, ny, nw, nh)
        prog.setUniformValue("u_dest_px", float(w), float(h))
        prog.setUniformValue("u_alpha", float(layer.get("alpha", 1.0)))
        shape = {"circle": 1, "square": 2, "vertical": 2}.get(
            str(layer.get("shape") or ""), 0)
        prog.setUniformValue("u_shape", int(shape))
        if kind == "color":
            col = layer["color"]
            a = col.alphaF()
            prog.setUniformValue("u_mode", 7)
            prog.setUniformValue(
                "u_color", col.redF() * a, col.greenF() * a,
                col.blueF() * a, a)
            prog.setUniformValue("u_uv_origin", 0.0, 0.0)
            prog.setUniformValue("u_uv_x", 1.0, 0.0)
            prog.setUniformValue("u_uv_y", 0.0, 1.0)
            f.glDrawArrays(0x0005, 0, 4)
            return
        if kind == "video":
            entry = self._video_textures(layer)
            if entry is None or not entry.get("textures"):
                return
            desc = entry.get("desc")
            if desc is None:
                # caiu p/ imagem convertida
                self._bind_entry(prog, entry)
                prog.setUniformValue("u_mode", 0)
                prog.setUniformValue("u_swap_rb", 0)
                self._set_uv(prog, layer, None)
                f.glDrawArrays(0x0005, 0, 4)
                return
            if int(desc["mode"]) == 0:
                # RGB empacotado (ex.: BGRA do AVFoundation/Mac)
                self._bind_entry(prog, entry)
                prog.setUniformValue("u_mode", 0)
                prog.setUniformValue(
                    "u_swap_rb", 1 if desc.get("swap_rb") else 0)
                self._set_uv(prog, layer, desc)
                f.glDrawArrays(0x0005, 0, 4)
                return
            self._bind_entry(prog, entry)
            prog.setUniformValue("u_mode", int(desc["mode"]))
            prog.setUniformValue("u_swap_uv",
                                 1 if desc["swap_uv"] else 0)
            prog.setUniformValue("u_yuv_scale",
                                 float(desc["yuv_scale"]))
            prog.setUniformValue("u_src_px", float(desc["disp_w"]),
                                 float(desc["disp_h"]))
            rows = desc["rows"]
            prog.setUniformValue("u_row0", *rows[0])
            prog.setUniformValue("u_row1", *rows[1])
            prog.setUniformValue("u_row2", *rows[2])
            prog.setUniformValue("u_offset", *desc["offset"])
            self._set_uv(prog, layer, desc)
            f.glDrawArrays(0x0005, 0, 4)
            return
        if kind == "image":
            img = layer.get("image")
            if img is None or img.isNull():
                return
            entry = self._image_entry(layer["key"], img)
            if entry is None:
                return
            self._bind_entry(prog, entry)
            prog.setUniformValue("u_mode", 0)
            prog.setUniformValue("u_swap_rb", 0)
            # imagem: UV simples c/ recorte de origem opcional
            desc = {"disp_w": img.width(), "disp_h": img.height(),
                    "rot": 0, "mirrored": False, "bottom_up": False,
                    "viewport": (0, 0, img.width(), img.height()),
                    "w": img.width(), "h": img.height()}
            self._set_uv(prog, layer, desc)
            f.glDrawArrays(0x0005, 0, 4)
            return

    def _bind_entry(self, prog, entry):
        for unit in range(3):
            prog.setUniformValue(f"u_tex{unit}", int(unit))
        for unit, tex in enumerate(entry.get("textures") or []):
            if tex is not None:
                tex.bind(unit)

    def _set_uv(self, prog, layer, desc):
        x, y, w, h = layer["rect"]
        if desc is None:
            origin, vx, vy = (0.0, 0.0), (1.0, 0.0), (0.0, 1.0)
        else:
            origin, vx, vy = _gpu_uv_vectors(
                desc, w, h, fit=layer.get("fit") or "crop",
                src_rect=layer.get("src_rect"))
        prog.setUniformValue("u_uv_origin", float(origin[0]),
                             float(origin[1]))
        prog.setUniformValue("u_uv_x", float(vx[0]), float(vx[1]))
        prog.setUniformValue("u_uv_y", float(vy[0]), float(vy[1]))

    def _paint_pvw_chrome(self):
        """Moldura + botão ▶/⏸ do PVW por cima da cena GPU."""
        try:
            owner = self.owner
            p = QPainter(self)
            try:
                p.setRenderHint(QPainter.Antialiasing, True)
                p.setPen(QPen(QColor(50, 80, 110), 2))
                p.setBrush(Qt.NoBrush)
                p.drawRect(0, 0, max(1, self.width() - 1),
                           max(1, self.height() - 1))
                wr = owner._watermark_rect()
                if wr is not None:
                    fx, fy, fw, fh = owner._frame()
                    wr = wr.translated(-fx, -fy)
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(0, 0, 0, 130))
                    p.drawEllipse(wr)
                    p.setPen(QPen(QColor(255, 255, 255, 210), 2))
                    p.setBrush(QColor(255, 255, 255, 210))
                    playing = bool(getattr(
                        self.controller.capture, "bg_playing", False))
                    if playing:
                        bw = max(3, wr.width() // 7)
                        gap = max(3, wr.width() // 6)
                        bh = int(wr.height() * 0.42)
                        cx, cy = wr.center().x(), wr.center().y()
                        p.fillRect(cx - gap, cy - bh // 2, bw, bh,
                                   QColor(255, 255, 255, 220))
                        p.fillRect(cx + gap - bw, cy - bh // 2, bw, bh,
                                   QColor(255, 255, 255, 220))
                    else:
                        tri = QPolygon([
                            QPoint(wr.x() + int(wr.width() * 0.36),
                                   wr.y() + int(wr.height() * 0.28)),
                            QPoint(wr.x() + int(wr.width() * 0.36),
                                   wr.y() + int(wr.height() * 0.72)),
                            QPoint(wr.x() + int(wr.width() * 0.74),
                                   wr.y() + int(wr.height() * 0.50)),
                        ])
                        p.drawPolygon(tri)
            finally:
                p.end()
        except Exception:
            pass


def _gpu_attach(owner, controller, kind):
    """Cria (1x) a superfície GPU filha do widget do Monitor B."""
    gl = getattr(owner, "_gpu_widget", None)
    if gl is None and GPU_WIDGET_OK:
        try:
            gl = _GpuSceneWidget(owner, controller, kind)
            owner._gpu_widget = gl
        except Exception:
            owner._gpu_widget = None
            gl = None
    return gl


def _gpu_sync_geometry(owner, kind):
    """Posiciona a superfície GPU sobre a área da cena do dono."""
    gl = getattr(owner, "_gpu_widget", None)
    if gl is None:
        return None
    try:
        if kind == "pvw":
            x, y, w, h = owner._frame()
        else:
            mode = getattr(owner.controller, "cap_fill_mode",
                           "fill") or "fill"
            if mode == "fill":
                mode = "stretch"
            x, y, w, h = place_1080(owner.width(), owner.height(),
                                    mode)
        gl.setGeometry(int(x), int(y), max(1, int(w)), max(1, int(h)))
    except Exception:
        pass
    return gl


class CapturePreview(QWidget):
    """PVW da captura + overlays (preview da cena 1080p).
    Arrastar/scroll aqui ajusta SÓ o overlay da captura (independente do telão crono).
    """

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setMinimumSize(200, 180)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet("background:#0A0E14; border:1px solid #3A6080; border-radius:8px;")
        self.setCursor(Qt.SizeAllCursor)
        self.setToolTip(
            "CAPTURA + FUNDO (mouse)\n"
            "• Clique no vídeo 1 ou 2 = play/pause daquele vídeo\n"
            "• Arrastar câmera = move livre até os cantos\n"
            "• Scroll na câmera = tamanho\n"
            "• Arrastar/scroll no vídeo = posição/tamanho\n"
            "• Scroll no cronômetro/relógio = fonte"
        )
        self._drag_which = None
        self._gpu_widget = None
        _gpu_attach(self, controller, "pvw")
        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 fps PVW — vídeo mais fluido
        self._timer.timeout.connect(self._safe_tick)
        self._timer.start()
        self._tick_busy = False

    def resizeEvent(self, event):
        super().resizeEvent(event)
        _gpu_sync_geometry(self, "pvw")

    def _frame(self):
        W, H = max(1, self.width()), max(1, self.height())
        ar = CANVAS_W / float(CANVAS_H)
        if W / float(H) > ar:
            fh = H
            fw = int(fh * ar)
        else:
            fw = W
            fh = int(fw / ar)
        return (W - fw) // 2, (H - fh) // 2, fw, fh

    def _hit(self, pos):
        """Retorna 'crono' | 'clock' | 'media' | None."""
        c = self.controller
        fx, fy, fw, fh = self._frame()
        scale = fw / float(CANVAS_W)
        # overlays primeiro (prioridade de clique)
        items = []
        if c.capture.overlay_crono:
            items.append(("crono", c.crono_text_cap(), c.font_crono_cap, c.pos_crono_cap))
        if c.capture.overlay_clock and c.show_clock:
            items.append(("clock", c.clock_text(), c.font_clock_cap, c.pos_clock_cap))
        if getattr(c, "footer_cap_active", False) and (getattr(c, "footer_cap_text", "") or "").strip():
            items.append(("footer_cap", c.footer_cap_text, c.footer_cap_font, c.pos_footer_cap))
        for which, text, size, npos in items:
            if not text:
                continue
            ps = max(8, int(size * scale))
            fm = QFontMetrics(QFont("Segoe UI", ps, QFont.Bold))
            tw, th = fm.horizontalAdvance(text), fm.height()
            cx = fx + int(npos[0] * fw)
            cy = fy + int(npos[1] * fh)
            r = QRect(cx - tw // 2 - 12, cy - th // 2 - 12, tw + 24, th + 24)
            if r.contains(pos):
                return which
        # área da mídia (câmera/imagem)
        try:
            stage = c.capture
            has_media = (
                (stage.camera_on and stage.camera_frame is not None and not stage.camera_frame.isNull())
                or (stage.image is not None and not stage.image.isNull())
            )
            if has_media:
                stage = c.capture
                mscale = float(getattr(stage, "media_scale", 1.0) or 1.0)
                nx, ny = getattr(stage, "media_pos", (0.5, 0.5))
                shape = str(getattr(stage, "cam_shape", "full") or "full")
                cam_on = stage.camera_on and stage.camera_frame is not None and not stage.camera_frame.isNull()
                if cam_on:
                    fr = stage.camera_frame
                    r1080 = camera_dest_rect(
                        max(1, fr.width()), max(1, fr.height()),
                        shape, mscale, (nx, ny), CANVAS_W, CANVAS_H,
                    )
                    sx = fw / float(CANVAS_W)
                    sy = fh / float(CANVAS_H)
                    r = QRect(
                        fx + int(r1080.x() * sx),
                        fy + int(r1080.y() * sy),
                        max(20, int(r1080.width() * sx)),
                        max(20, int(r1080.height() * sy)),
                    )
                else:
                    mw = int(fw * min(1.0, mscale))
                    mh = int(fh * min(1.0, mscale))
                    mcx = fx + int(nx * fw)
                    mcy = fy + int(ny * fh)
                    r = QRect(mcx - mw // 2, mcy - mh // 2, mw, mh)
                if r.contains(pos):
                    return "media"
            # 2º vídeo/imagem — hit "video2" (play independente)
            vf2 = getattr(stage, "video_frame2", None)
            img2 = getattr(stage, "image2", None)
            src2 = None
            try:
                if vf2 is not None and not vf2.isNull():
                    src2 = vf2
                elif img2 is not None and not img2.isNull():
                    src2 = img2
            except Exception:
                src2 = img2
            if src2 is not None and not src2.isNull() and getattr(stage, "show_image2", True):
                sc = max(0.06, min(3.0, float(getattr(stage, "vid2_scale", 0.4) or 0.4)))
                nx, ny = getattr(stage, "vid2_pos", (0.8, 0.75))
                pw, ph = max(1, src2.width()), max(1, src2.height())
                ar = pw / float(ph)
                if fw / float(max(1, fh)) > ar:
                    mh = max(16, int(fh * sc))
                    mw = max(16, int(mh * ar))
                else:
                    mw = max(16, int(fw * sc))
                    mh = max(16, int(mw / ar))
                mcx = fx + int(float(nx) * fw)
                mcy = fy + int(float(ny) * fh)
                r2 = QRect(mcx - mw // 2, mcy - mh // 2, mw, mh)
                if r2.contains(pos):
                    return "video2"
            # vídeo 1 (fundo) — hit "video1"
            kind = str(getattr(stage, "bg_kind", "") or "")
            vf = getattr(stage, "video_frame", None)
            has_v1 = kind in ("video", "gif") and (
                (vf is not None and not vf.isNull())
                or (stage.image is not None and not stage.image.isNull())
            )
            if has_v1:
                src = vf if (vf is not None and not vf.isNull()) else stage.image
                sc = max(0.08, min(1.5, float(getattr(stage, "bg_scale", 1.0) or 1.0)))
                nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
                pw, ph = max(1, src.width()), max(1, src.height())
                ar = pw / float(ph)
                if fw / float(max(1, fh)) > ar:
                    mh = max(16, int(fh * sc))
                    mw = max(16, int(mh * ar))
                else:
                    mw = max(16, int(fw * sc))
                    mh = max(16, int(mw / ar))
                mcx = fx + int(float(nx) * fw)
                mcy = fy + int(float(ny) * fh)
                r1 = QRect(mcx - mw // 2, mcy - mh // 2, mw, mh)
                if r1.contains(pos):
                    return "video1"
            if stage.image is not None and not stage.image.isNull():
                return "bg"
        except Exception:
            pass
        return None

    def _watermark_rect(self):
        """Botão discreto ▶/⏸ no canto do PVW captura (só vídeo/GIF)."""
        kind = str(getattr(self.controller.capture, "bg_kind", "image") or "image")
        if kind not in ("video", "gif"):
            return None
        fx, fy, fw, fh = self._frame()
        s = max(26, min(40, fh // 14))
        return QRect(fx + 10, fy + fh - s - 10, s, s)

    def _watermark_hit(self, pos):
        r = self._watermark_rect()
        return r is not None and r.contains(pos)

    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        pos = e.position().toPoint() if hasattr(e, "position") else e.pos()
        if self._watermark_hit(pos):
            try:
                self.controller._toggle_video1_play()
            except Exception:
                pass
            self._drag_which = None
            self.update()
            return
        which = self._hit(pos)
        self._drag_which = which
        self._press_pos = pos
        self._dragged = False
        self._pending_cap_adj = None
        self._pending_video_toggle = None
        if which in ("video1", "video2"):
            self._pending_video_toggle = which
        if which == "crono":
            c = self.controller
            fx, fy, fw, fh = self._frame()
            cx = fx + int(c.pos_crono_cap[0] * fw)
            cy = fy + int(c.pos_crono_cap[1] * fh)
            delta = 1 if pos.y() < cy else -1
            unit = 60 if pos.x() < cx else 1
            self._pending_cap_adj = (delta, unit)

    def mouseMoveEvent(self, e):
        if not self._drag_which:
            return
        pos = e.position().toPoint() if hasattr(e, "position") else e.pos()
        if hasattr(self, "_press_pos") and self._press_pos is not None:
            if abs(pos.x() - self._press_pos.x()) + abs(pos.y() - self._press_pos.y()) > 6:
                self._dragged = True
        fx, fy, fw, fh = self._frame()
        if fw < 1 or fh < 1:
            return
        nx = (pos.x() - fx) / float(fw)
        ny = (pos.y() - fy) / float(fh)
        c = self.controller
        if self._drag_which == "crono":
            nx, ny = clamp_norm_pos(c.crono_text_cap(), c.font_crono_cap, nx, ny)
            c.pos_crono_cap = (nx, ny)
        elif self._drag_which == "clock":
            nx, ny = clamp_norm_pos(c.clock_text(), c.font_clock_cap, nx, ny)
            c.pos_clock_cap = (nx, ny)
        elif self._drag_which == "media":
            s = float(getattr(c.capture, "media_scale", 0.42) or 0.42)
            shape = str(getattr(c.capture, "cam_shape", "full") or "full").lower()
            fr = getattr(c.capture, "camera_frame", None)
            if fr is not None and not fr.isNull():
                frame_ar = max(0.1, fr.width() / float(max(1, fr.height())))
            else:
                frame_ar = 16 / 9
            nx, ny = clamp_camera_norm(nx, ny, s, shape, frame_ar)
            c.capture.media_pos = (nx, ny)
        elif self._drag_which in ("media2", "video2"):
            s = float(getattr(c.capture, "vid2_scale", 0.5) or 0.5)
            shape2 = str(getattr(c.capture, "vid2_shape", "full") or "full").lower()
            src = getattr(c.capture, "video_frame2", None) or getattr(c.capture, "image2", None)
            if src is not None and not src.isNull():
                ar = max(0.1, src.width() / float(max(1, src.height())))
            else:
                ar = 16 / 9
            if shape2 in ("circle", "square", "vertical"):
                nx, ny = clamp_camera_norm(nx, ny, s, shape2, ar)
            else:
                nx, ny = clamp_layer_norm(nx, ny, s, ar)
            c.capture.vid2_pos = (nx, ny)
        elif self._drag_which in ("bg", "video1"):
            s = float(getattr(c.capture, "bg_scale", 1.0) or 1.0)
            shape_v = str(getattr(c.capture, "bg_shape", "full") or "full").lower()
            src = getattr(c.capture, "video_frame", None) or getattr(c.capture, "image", None)
            if src is not None and not src.isNull():
                ar = max(0.1, src.width() / float(max(1, src.height())))
            else:
                ar = 16 / 9
            if shape_v in ("circle", "square", "vertical"):
                nx, ny = clamp_camera_norm(nx, ny, s, shape_v, ar)
            else:
                nx, ny = clamp_layer_norm(nx, ny, s, ar)
            c.capture.bg_pos = (nx, ny)
        elif self._drag_which == "footer_cap":
            nx, ny = clamp_norm_pos(
                getattr(c, "footer_cap_text", "") or " ",
                int(getattr(c, "footer_cap_font", 42) or 42),
                nx, ny,
            )
            c.pos_footer_cap = (nx, ny)
        self.update()
        try:
            for w in c.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def mouseReleaseEvent(self, e):
        # clique simples: cronômetro OU play/pause independente do vídeo clicado
        if not getattr(self, "_dragged", False):
            if (
                getattr(self, "_pending_cap_adj", None)
                and self._drag_which == "crono"
            ):
                delta, unit = self._pending_cap_adj
                c = self.controller
                c.total_seconds_cap = max(
                    0, min(359999, int(c.total_seconds_cap) + delta * unit)
                )
                # limpa esgotado se usuário ajusta tempo
                try:
                    c.expired_cap_active = False
                    c.overtime_running_cap = False
                    c.overtime_seconds_cap = 0.0
                except Exception:
                    pass
                try:
                    c.atualizar_texto_cronometro_cap()
                except Exception:
                    pass
                try:
                    c._update_vidq_total_label()
                except Exception:
                    pass
                self.update()
                try:
                    for w in c.capture_outputs.values():
                        w.update()
                except Exception:
                    pass
            elif getattr(self, "_pending_video_toggle", None) == "video1":
                try:
                    self.controller._toggle_video1_play()
                except Exception:
                    pass
                self.update()
            elif getattr(self, "_pending_video_toggle", None) == "video2":
                try:
                    self.controller._toggle_video2_play()
                except Exception:
                    pass
                self.update()
        self._pending_cap_adj = None
        self._pending_video_toggle = None
        self._drag_which = None
        self._press_pos = None
        self._dragged = False

    def wheelEvent(self, event):
        c = self.controller
        delta = 1 if event.angleDelta().y() > 0 else -1
        pos = event.position().toPoint() if hasattr(event, "position") else event.pos()
        which = self._hit(pos)
        if which == "crono":
            # scroll no número: tamanho da fonte do cronômetro da captura
            c.font_crono_cap = max(24, min(900, int(c.font_crono_cap) + delta * 8))
            try:
                nx, ny = clamp_norm_pos(c.crono_text_cap(), c.font_crono_cap, *c.pos_crono_cap)
                c.pos_crono_cap = (nx, ny)
            except Exception:
                pass
        elif which == "clock":
            c.font_clock_cap = max(24, min(900, int(c.font_clock_cap) + delta * 8))
            try:
                nx, ny = clamp_norm_pos(c.clock_text(), c.font_clock_cap, *c.pos_clock_cap)
                c.pos_clock_cap = (nx, ny)
            except Exception:
                pass
        elif which == "footer_cap":
            c.footer_cap_font = max(16, min(300, int(c.footer_cap_font) + delta * 4))
            try:
                nx, ny = clamp_norm_pos(
                    c.footer_cap_text or " ", c.footer_cap_font, *c.pos_footer_cap
                )
                c.pos_footer_cap = (nx, ny)
                if hasattr(c, "spin_footer_cap_font"):
                    c.spin_footer_cap_font.blockSignals(True)
                    c.spin_footer_cap_font.setValue(c.footer_cap_font)
                    c.spin_footer_cap_font.blockSignals(False)
            except Exception:
                pass
        else:
            mods = event.modifiers() if hasattr(event, "modifiers") else Qt.NoModifier
            if which in ("media2", "video2"):
                s = float(getattr(c.capture, "vid2_scale", 0.4) or 0.4)
                s = max(0.06, min(3.0, s + delta * 0.06))  # até ~tela cheia / close-up
                c.capture.vid2_scale = s
                src = getattr(c.capture, "video_frame2", None) or getattr(c.capture, "image2", None)
                ar = (src.width() / float(max(1, src.height()))) if src is not None and not src.isNull() else (16 / 9)
                shape2 = str(getattr(c.capture, "vid2_shape", "full") or "full").lower()
                nx, ny = clamp_camera_norm(*c.capture.vid2_pos, s, shape2, ar)
                c.capture.vid2_pos = (nx, ny)
                try:
                    c._set_pvw_status(f"Vídeo sobre · {int(s * 100)}%")
                except Exception:
                    pass
            elif which in ("video1", "bg"):
                s = float(getattr(c.capture, "bg_scale", 1.0) or 1.0)
                s = max(0.06, min(3.0, s + delta * 0.06))
                c.capture.bg_scale = s
                src = getattr(c.capture, "video_frame", None) or getattr(c.capture, "image", None)
                ar = (src.width() / float(max(1, src.height()))) if src is not None and not src.isNull() else (16 / 9)
                nx, ny = clamp_layer_norm(*c.capture.bg_pos, s, ar)
                c.capture.bg_pos = (nx, ny)
                try:
                    c._set_pvw_status(f"Fundo · {int(s * 100)}%")
                except Exception:
                    pass
            else:
                s = float(getattr(c.capture, "media_scale", 0.42) or 0.42)
                s = max(0.06, min(3.0, s + delta * 0.06))
                c.capture.media_scale = s
                shape = str(getattr(c.capture, "cam_shape", "full") or "full").lower()
                fr = getattr(c.capture, "camera_frame", None)
                frame_ar = (fr.width() / float(max(1, fr.height()))) if fr is not None and not fr.isNull() else (16 / 9)
                nx, ny = clamp_camera_norm(*c.capture.media_pos, s, shape, frame_ar)
                c.capture.media_pos = (nx, ny)
                try:
                    if hasattr(c, "slider_cam_size"):
                        c.slider_cam_size.blockSignals(True)
                        c.slider_cam_size.setValue(int(round(s * 100)))
                        c.slider_cam_size.blockSignals(False)
                    if hasattr(c, "lbl_cam_size"):
                        c.lbl_cam_size.setText(f"{int(s * 100)}%")
                    c._set_pvw_status(f"Câmera {int(s * 100)}%")
                except Exception:
                    pass
        self.update()
        try:
            for w in c.capture_outputs.values():
                w.update()
        except Exception:
            pass
        event.accept()

    def _safe_tick(self):
        """Não empilha update; reduz FPS sob carga alta."""
        if getattr(self, "_tick_busy", False):
            return
        c = getattr(self, "controller", None)
        if c is not None and getattr(c, "_paint_cap_busy", False):
            return
        # v1.7.3: sem cena nova, sem redesenho (frame novo chega
        # pelo _request_cap_repaint; relógio/overlay pela rede de
        # segurança de 500 ms do _cap_needs_present)
        try:
            if c is not None and not c._cap_needs_present(self):
                return
        except Exception:
            pass
        # v1.7.4: telão aberto = prioridade dele; PVW em meia
        # taxa (~15 fps) p/ não roubar GUI da apresentação
        try:
            if (c is not None and getattr(c, "capture_outputs", None)
                    and c._cap_live()):
                self._pvw_half = not getattr(self, "_pvw_half", False)
                if self._pvw_half:
                    return
        except Exception:
            pass
        self._tick_busy = True
        try:
            gl = getattr(self, "_gpu_widget", None)
            if gl is not None and gl.isVisible():
                _gpu_sync_geometry(self, "pvw")
                gl.update()
            else:
                self.update()
        finally:
            self._tick_busy = False

    def paintEvent(self, event):
        # GPU visível cobre a cena: CPU só pinta o fundo do PVW
        gl = getattr(self, "_gpu_widget", None)
        if gl is not None and gl.isVisible():
            p = QPainter(self)
            p.fillRect(self.rect(), QColor(10, 14, 20))
            p.end()
            return
        p = QPainter(self)
        try:
            _live = self.controller._cap_live()
        except Exception:
            _live = False
        p.setRenderHint(QPainter.SmoothPixmapTransform, not _live)
        p.setRenderHint(QPainter.Antialiasing, not _live)
        try:
            self._seen_cap_sig = \
                self.controller._cap_composite_signature()
            self._last_cap_paint_t = time.time()
        except Exception:
            pass
        p.fillRect(self.rect(), QColor(10, 14, 20))
        ox, oy, dw, dh = letterbox_1080(p, self.width(), self.height())
        # frame compartilhado (1 composição 1080p por ciclo)
        img = None
        try:
            img = self.controller._get_capture_composite_frame()
        except Exception:
            img = None
        if img is None or img.isNull():
            img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
            img.setDevicePixelRatio(1.0)
            img.fill(Qt.black)
            ip = QPainter(img)
            try:
                self.controller.paint_capture_scene(ip, CANVAS_W, CANVAS_H)
            finally:
                ip.end()
        p.drawImage(QRect(ox, oy, dw, dh), img)
        # moldura
        p.setPen(QPen(QColor(50, 80, 110), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(ox, oy, dw, dh)
        wr = self._watermark_rect()
        if wr is not None:
            p.setRenderHint(QPainter.Antialiasing, True)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 130))
            p.drawEllipse(wr)
            p.setPen(QPen(QColor(255, 255, 255, 210), 2))
            p.setBrush(QColor(255, 255, 255, 210))
            playing = bool(getattr(self.controller.capture, "bg_playing", False))
            if playing:
                # pausa
                bw = max(3, wr.width() // 7)
                gap = max(3, wr.width() // 6)
                bh = int(wr.height() * 0.42)
                cx, cy = wr.center().x(), wr.center().y()
                p.fillRect(cx - gap, cy - bh // 2, bw, bh, QColor(255, 255, 255, 220))
                p.fillRect(cx + gap - bw, cy - bh // 2, bw, bh, QColor(255, 255, 255, 220))
            else:
                tri = QPolygon([
                    QPoint(wr.x() + int(wr.width() * 0.36), wr.y() + int(wr.height() * 0.28)),
                    QPoint(wr.x() + int(wr.width() * 0.36), wr.y() + int(wr.height() * 0.72)),
                    QPoint(wr.x() + int(wr.width() * 0.74), wr.y() + int(wr.height() * 0.50)),
                ])
                p.drawPolygon(tri)
        p.end()


class CaptureOutput(QWidget):
    """Saída fullscreen da cena captura+overlay em monitor externo (conteúdo 1080p)."""

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self._blackout = False
        self._screen_idx = 0
        self.setWindowTitle("Captura + Overlay")
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("background:#000;")
        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 fps telão — vídeo fluido
        self._timer.timeout.connect(self._safe_tick)
        self._timer.start()
        self._tick_busy = False

    def set_blackout(self, on):
        self._blackout = bool(on)
        gl = getattr(self, "_gpu_widget", None)
        if gl is not None and gl.isVisible():
            gl.update()
        self.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        _gpu_sync_geometry(self, "output")

    def show_on_screen(self, screen_index, fullscreen=True):
        show_output_window(self, screen_index, fullscreen)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            try:
                self.controller.emergency_escape()
            except Exception:
                self.close()
            event.accept()
            return
        super().keyPressEvent(event)

    def _safe_tick(self):
        if getattr(self, "_tick_busy", False):
            return
        c = getattr(self, "controller", None)
        if c is not None and getattr(c, "_paint_cap_busy", False):
            return
        editing = bool(c is not None and getattr(c, "_cap_text_edit_busy", False))
        self._tick_n = int(getattr(self, "_tick_n", 0)) + 1
        if editing and (self._tick_n % 3):
            return
        try:
            if c is not None and not c._cap_needs_present(self):
                return
        except Exception:
            pass
        self._tick_busy = True
        try:
            gl = getattr(self, "_gpu_widget", None)
            if gl is not None and gl.isVisible():
                _gpu_sync_geometry(self, "output")
                gl.update()
            else:
                self.update()
        finally:
            self._tick_busy = False

    def paintEvent(self, event):
        gl = getattr(self, "_gpu_widget", None)
        if gl is not None and gl.isVisible():
            p = QPainter(self)
            p.fillRect(self.rect(), QColor(0, 0, 0))
            p.end()
            return
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0))
        if self._blackout:
            p.end()
            return
        try:
            _live = self.controller._cap_live()
        except Exception:
            _live = False
        p.setRenderHint(QPainter.SmoothPixmapTransform, not _live)
        try:
            self._seen_cap_sig = \
                self.controller._cap_composite_signature()
            self._last_cap_paint_t = time.time()
        except Exception:
            pass
        # Mesmo modo do combo da captura.
        # "fill" no telão = esticar (preenche sem faixas e SEM cortar a câmera nos cantos)
        mode = getattr(self.controller, "cap_fill_mode", "fill") or "fill"
        if mode == "fill":
            mode = "stretch"  # preencher tela inteira sem fatiar o conteúdo 1080p
        ox, oy, dw, dh = place_1080(self.width(), self.height(), mode)
        img = None
        try:
            img = self.controller._get_capture_composite_frame()
        except Exception:
            img = None
        if img is None or img.isNull():
            img = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32_Premultiplied)
            img.setDevicePixelRatio(1.0)
            img.fill(Qt.black)
            ip = QPainter(img)
            try:
                self.controller.paint_capture_scene(ip, CANVAS_W, CANVAS_H)
            finally:
                ip.end()
        p.drawImage(QRect(ox, oy, dw, dh), img)
        p.end()



# ---------------------------------------------------------------------------
# Controle remoto pelo iPhone (v1.3.0; página refeita na v1.3.9) — HTTP local
# ---------------------------------------------------------------------------
# O app serve uma página de controle (celular) na mesma rede Wi-Fi e uma
# API JSON. O iPhone abre http://<IP-do-computador>:8765 (ou aponta a
# câmera para o QR code do botão "📱 iPhone" no topo do programa) e
# controla o cronômetro do desktop: iniciar/pausar, zerar, +/−1 min,
# +/−10 s, tempos prontos, tempo personalizado, aviso ao telão, blackout
# e modo regressiva/progressiva. A página tem visual de app (ícone para
# "Adicionar à Tela de Início", tela cheia, botões grandes) e funciona
# sem internet: tudo embutido, nenhuma fonte/CDN externa. Sem
# dependências externas (só a biblioteca padrão do Python; o QR code é
# gerado por um codificador mínimo embutido abaixo). Os comandos chegam
# numa fila e são aplicados pela thread principal do Qt, para não tocar
# na interface fora da thread certa.

# Ícone 180x180 (logo A Media sobre preto) para a Tela de Início do iPhone.
_REMOTE_ICON_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAALQAAAC0CAMAAAAKE/YAAAABgFBMVEXA1eS/wc3otoyttcv6p1TIprz8qD37mSfug4L6g0L6ih/5"
    "fR/8igb7gwT6fwb6egaY0POTut6grsR/rdaUpcGRm7p6n79cndCIk7eBh65wja5ufplUjcJTfqwugtEHfuf6cSL7cQP6ZQb5YAX6"
    "WQP7UgP7SwL8RQHvaULrUVPUUXVtao9PaIctabULcNYKZMkBcN0BZNBLV3BGSWAfTpQBW8cBVsEBTbbVNrPZOzqnMqK1LljCGMe/"
    "G5OgHnicDqR5IHtEMFWAEZBSEFt9CZxiCYRDB1QsNk0hKDoaHS8hCS0uBTglBS0fBSUZBSAnAzAeAyQaAyAXAhsMJlMMFiwHECQA"
    "ECoKCxsBChsACx8KBhgBBxcBBRAABhwABRMUAhkSAhUPAhQNAhEKAg0GAgkAAxEBAwoCAggDAgUCAgQBAgMaAR8PARQMARALAQ0I"
    "AQsFAQcCAQUCAQMBAQYBAQMBAQIBAQEBAQAAAQwAAQEAAQASABkBAAIAAAwAAAIAAACCjSC7AAAXkUlEQVR42u1c+VsiObfGob9x"
    "V0BEFrFdumdswVbBBRTFdmERUGDQ1nYBBAUXNoXY2kr+9XtSbEmqcPreH+7z3OdWesBaUsWbk5P3nJOcjAL/HywKGbQMWgYtg5ZB"
    "y6Bl0DJoGbQMWgYtg5ZBy6Bl0DJoGbQMWgYtg5ZBy6Bl0DJoGbQMWgYtg5ZBy6D/26Cf66foGQmFHGLh6LX2t369XsgZZq4Ipy+o"
    "ytZjyovwJGYefSb/vTxXkfi5Jyy+hBjQL6j+sip6EV6On1k8SAT6mT1/kazNP/r6KvEm+l34nV+tCZMG3axWQ4+5Q+pdmK1bv4Tr"
    "0hQ/g6n7tfOX+iO4cb9W4akuzmZft36x8UYWdE05sMQDEmrQgIVFcsFNxWp81yrV34NrAHGzyUJ9+qx5WL+OcUNXsQj0c71e/Vca"
    "L8C4IQaMm++p1cAUANz88fr7W5eptjQewph+L2qgaQmiVa1x2F7STXXAlAJR/YNbgmhJDyMpnaI7AUv1iIQGY4nLlBJKgH7Gog7E"
    "zV/DiBYJ88N812IRAgYzZjW11Xj+BsVhjU+zP1ugm10gMWhp4XOg/0V+ohOMf1/M9d6lHhSDbjA1pdeU8iOu00XHlFJRPSAxyngV"
    "ZDqPVjh2KLZTD+pZ6rebgJqDqKEwTY3HtO5hzHYvYqpTKkgTGk0azd9vvb45nkQWkR5EmB59rXEsKrTtpMimcdxsGMs8EurT+ikk"
    "gZJWEwr0U6MXWlVagKlHRahbSoUZLRExpPgyEjEzaqFo9Q8zSkXGheJISlhcW5i3tKi0CYeRLC83kfK02AojRm0RRdq8JFoDEfHc"
    "QSsblhIgOxYZZmB1tg1NIISR1PuRJAZaAi1JI1ozEKucLOPQeorF9MHrgpSOICzF3gwbNJWO6nOJgcj0crPbKINNsSKnaYhVHsTr"
    "Ef0i3FJfSrtaathkGMqZqL+/IvanWdVnRh1qxx6YdkuwRE/w+s6OCUomSHyDPsS4nZeHOKdGGmcbLpHqCtySKycT1EYeiH0NoplT"
    "WqeZIdEgMc4qSf4AYjqXdgmbHiDmH6UcQ5qkGSkjxuBVJdgDMxTAKST8uS2VstlSqfJMBWWsp4sQb0tElgJhLjpAbRWD9tNoWYhi"
    "RLGD0LyTLRag5AvFYvGGc2ikFFUSAmboi3b4xTzOUaHYy2P8N4w4E4bwa6WYTadyyeT9/X0yl0pnH8uIiZhYj4wTM2emOXebNT6I"
    "MyQtAbblabobaZ2t3KTzl4l4VCjx5GWqWOJNJG43nrjrSHLMsZeZtlPDWAo0Yt0J6jW3xXwiHo9GwqFQ+A5w3+eLlXegSZIPas+Z"
    "7ciKsw5IegqBJpBm7SdUyeYT0eB2oxyE45eFLDdBIg2Q1vFn1hFs+liIMVfUGxh5iymvVaVlS1vkUy4WkvHodle9ODbv7hK5dJaL"
    "Tzl2FWsJcSUxFddhCjSuwj+MXukQj/capM04G4G0hg2ATuzvbXR3/gnlw4eu1WBoP5HPVjgCw42pixraFxGXCFNEkp4X/Eb5sVzh"
    "HSZq5CIp0OwgZl6JHgqX0ZBnpq/vT6F8cGwHQ/FcoVStPqGHh+zNbWOwlCu3pXKpXK2Sp25vyzflcuW1Mb/2+ooqFTrEaUKrVEq3"
    "t5lMhsBmQwrMgecGIheE0i0kGr0f2uzu6+usge5aPQhFErli9qFSKhbT6WKl8vLy9ITKGeGsmL2toEr58TFTBwLyJ6ektBS7+WMg"
    "48z19fXZ2dnP6zqTciSKOGebmaxBkiyGSiDoSGCms6+vr7+fSPsPIuroZSGdThdSqXy+kC4+lB8eStlCKp/L5eA8k30sXV+dXVyc"
    "XRPYldtHAdV15rbM2f5yNvPz7OziVChQHWqzBCnhPVFTCK2ZDi70KuaT4dDmtIC5v79TEHUgGIlfAsBkIpG4T1zm08VSsZAip9F4"
    "4jKXvs78BCDHx6enZz9BwAAMTo4JKFCRlvJXK5nrM1Lv5OTo5PxUqF2GAfZE+XWIN1z0/DTLPC15VNK5OGh0Zx10jyBqD4g6ngBz"
    "E4kGA3dgbvLpQu4yEQ0FwuFINJG8BJAxn8/nPzk9g76/Oj0+Pzk5AdjXj0TyrzXtxeVHwHx8GIvFjo68JpP98BiadVt5rVbFfQ4P"
    "PEv4HuIJSiTYlWSkJej+fmEobgaBQSIRsDWe1dVQOBq/T94n4pGQZ3UzGArt78d//Dg3DQ0N6XwnIF8CzGI0Gq0nx6C416Ayj4+3"
    "6Pm5nAHFOPYO63Q6q0kxMjZiJ82CgVC6rVQYK4DooLc11cvP0TZ6JFu4jEcCG0TQAwN1/fizyxEIALjgQWDT4XCHgqEImEnSBo/L"
    "seqBW/v73/3Ksfn5MSuR7+nJsVXx8eNHXezk+PQCClHvzA2oxsXxuX1Y/fXjxyHFKFQwH0KzBOXPPFYQ5ydLmvHm3BodAt9mU4lI"
    "ePsLEfTgwMBgbSiCqAOBg+DB9mrXH46twMEBtABKMBhwOf74z2YguLd3KICeH/EegV6c+DtGANNoTDiBdoD2nl0TMZ+c27TaOQJ6"
    "dh5AQ4X6kATlbvmBSJryMKLiAMp4lov5eDiw3kMwD/aPO0FHOj8IQzEQ8GzMkEOHY3UbcB8EPJurq46ZD3/8Z9VzsBfzawjoMeMR"
    "lBOLer4GmhS///CcjNFjgv/KrtUA6BGNZnZsxCZUFlpFiOTlmTLSkpSH6ICvNiifEHBCMhranunr7xsYnOj/sjHeP9j35wfCeqAZ"
    "XTUT+QfAhDbA+R8fSIHzzb29Guj5ETvg8CrI8cfRf46OfBatVme0+oAvjk78NoNB26Fc+jg/aupQdJjgfsxrt9l9h6dkzJZf6o7y"
    "y3uTNby/81wiGn2w0Q2gBycGB9dda32DgzVR77pmevsHeno6a6bdswpib5QPjq0G6K9GEK9eTQ7nR//5x6YcGQOZj5G2xCzKobGx"
    "sZGROQCtUY6MjFj/sWjUQ3Bg9oJyZ8pUzCrN02yoVqtbyRaAOoig+wcmJvqnXe6NnsHBGuvtbrk3QFsGBgfBUn74D+hFZw+cQukb"
    "X3PtEvVYmP8KorbVBQ2gYxZytLBAjr2x4frl+Y9Qq8O4NP9Rp1DXLn0cswNZgqjf8fKepYN49FBMJcJE0DAEJwYHZly77mnQbcHA"
    "bIY9O1trgz1ra86Bnj9nHB86B0Dn19b6Bpzrbk8IQM8uzM/NzX/V+TRDcAT4R20KaMjYiHF2aX7ebBIaMDe7LGgRAT2vU8D33Nwy"
    "1B3zgYKU8XvsgTBmln5ql2+A76Jhz0wPiG9iYmDc4fLsrsFRj8B6nnBgZ2fD6XC7nX1f1qc7BwacbrdrbXzdtXuwvyeAXhgjn2HF"
    "14W50TnApFEvLczpTAalGbAr1AvzC6NajX5xYWFhtEMHoEcNytkRrVa/CG1dPD79+fjKTMFVJEBzg/TltVQkfLc53T/QOwigv7h2"
    "Ah73+AQc9nROA9WBadlyO7Z23c510rA115bHvb6+44nuh/YOYwB6aUS7srCgHgFQSjgYUsDR3JBuSD2yPP9VMbqw8NXqtSjNK3XQ"
    "X82WYY3JoFEYV+bnF0GriQMljrKZyRo26oE6pbQg6N7BQcA8IYgwCBoBoHud6w6H5yAUPdh1bUa2XI7OvoFp12444IKvKFD2/iFI"
    "emlpVAFfc3NLc2rl8sKSTmFeaBW4tTBmP7IZSMNGlbqVha+zVo2SjMOxuYX52aPmUGznmmLx1NIzKuYSkeDmNIy1icmJwS8uNxi7"
    "7Q1og3NjHawKGJhgJOLZ/uVxTfcM9q5vhQ8CW567ULBmEQH08uiwdmVpaRn+apaXlkY6AOfcLCmLs7OkPTDe7HrSCaMaI3yPKNRz"
    "C0tQoE2zsZOL61d2ZkNqLo+Nk8qE78Cw9ALXTU5O9IKggY0DW9Pja+6Z7k5Cc2BTQmGQ/kwPGaWrB0DWxMwQ0ETSANamNa8sL88Z"
    "rRoAP6IxL4PQ9Xq9RqEfVpAT67ldqYVOEEAvgV0EtEYdURgCOlPG7EKx1DoivfxVLRG+C29+Ad6YmJqamHa5tgHzwZZ7fWa6B/hZ"
    "sOUBwaqAyk+vdzm2D8D32CYGvqYeKyujdptmEbDDH8Cu05PvMaPVpBwy27S6laXlMYtGMbu8tGzWkLMh0jSzSaOtg74uV99ZG8c8"
    "jQPqG/BJwVUaB9WYnJocnIFhSCy1A6Tc09M7OdHtWK1j7u6dnFxfF8yk20GM+MHe/n4NNLCxcXHWeCSANto0ViL30bE5gG5SLpIm"
    "jECHLC+blVo4GdEsQjuUpA+WZmNEp58Qu2rG+NP0vFm9M7IFwVWamJqcJIJ2uHa3NxwzXd2AuBcaMrEGUt1aXV2dAcwTM67pic4u"
    "x6prDZwR4jHVQJvt53aNfth7ZFOuwJnPqrSurCzD4cqs0WbQL5Lj2qmGgDZ3kHbMzpFmLMZOrzJlLvqTdJhaa/KVMggaNHocEE99"
    "mgJUDsfMtIAYIE9NTK65AKPb0QWQp6acLpdzcqq3u6trulvwmEL7fqXRbB72np/4fWDIbR2zi4uGmN+iNC4uLq7Mmk2+Q7tWC4cr"
    "i6PwZR7Wk1YNaxaFJpDLMcLTT8zEmcifZud0UAX47i68PTNBMH+aGp+py7gXMEIbPm+sfyEy3ZgijXKug5khR5Nwv7sbbmzv7dlt"
    "VostdnJ+fg6ukddisphsRyeHXotBP2ww2cAJjXktw3qDwaAZ1usNJo3BMGyx6ZUGs9Go1Ot1psOz6/Lrk8TkJrt8QZN0OZ2PR4Ib"
    "03XM3QRu7/j4+OSnT58mJ53r69Pj3TAUt5xw3+neAeu46SR6BGVyctrh3otfvb29XZyfQ6BFwsO3t6tzCLlOr06/E9eU+HjnFz8g"
    "JIsdknALPn6//wTOvV6f8BWDiLLMrNe2Y48m5gqx4BHPDMH4aXK8XoSzT1NO4LzxyfHu7q7VrQ3n2oZ79yB8F9hxb6w5nZ8/TU2t"
    "re+G9/e9Nih2/+m54NVfXJDQ9lg4Pj0/rkUCcPn0vFYuri7g2vnV1dXFBXwJoXmmzMyJSiwzM7E6KEc+IQi6iRm04tPnz3AKkF1f"
    "AH436IFjy+3e2Q2QYDF+sL27s7OzBrqy5YmE938YVUKxXZH46kqYJrgQwAtx+vFpvRyfC6d+u/eYHEIjatevIHZB9Aq21Dois+ZX"
    "qVvwyRpmAPyZFIANkKGQ43GivGBgwr/Abocjd/H7X+GAe33NvRsMh/bjV2aVN+a3D6nsbxDKQuD39vP72dvZ2U/yuTq9evsJR0Sq"
    "b1c/3y5OrYrht6uLn29XVz8h1np7I7Hva5VbdGyzEoCaUVYCYvAvBCv5/NVAvOF273oCO044nwJRw4i7I/O/kWgcyq/7iMu1FfgF"
    "co7/eDOr/OVH7FUZ/TqrVe29tuvUOvv1td+q1Zq8me/gc5h8jz6LBaIX23evXqG02K58NpPJfnb4zQLhS7UiTg2QzmGqhwI3xCcF"
    "viN4oRDEfwmIQRfC4cjuBpE7iBoMDJjtUCR+f3mfjMcTQfd2NB4hEzYFAvrxuupX6XygJEafSaWzDqlsPrXKZFRbv+sVWqNa7bOr"
    "FQqtWmEC2ugYttg7FBqlwgItUCgsTHoAknBNuVn0m7qgBcSAmQDeAoXdDezFo2EIureccGu8JuqDYDiazOfzufvkfTySjwPk+1wh"
    "8wig4V12ldWvVnmJxKs4plNbVSaMD39YVcbHR7taT9TnzK5V+G1q/aN/WGHLfDMoLIaOYX+KWcPAuE2+RxM30WjBsBDEf//92blJ"
    "AG8HIiDNSDgcCoZ31wD0Z2EorgLoeDJdTKcLOSj39/eXuXwxU66aVSar1aga8vtURowBLJCJTgXSNtn8aZPKZLdb1WrbkCaFfQaF"
    "16Yern7TKu1eu0GpMShsXPpAmykEKq4lE9LR8G5N0H//9RlCvkD016949C4Sjcaj0XDY4/4MramJmkyRJdOlEln+SqVyeWEC8qYC"
    "oIegWP3YpzYR0EM6Urxeo1qlsphVWlIMtiFtGvsNim8AGn/TK4e1mmGwOAo7pqa62wxExOR/3RC+OwBB/03KX85113akvkiUAEnG"
    "YextrcHNv8anp7sdm8FQJFkoVoByssViMZO5qRA2AtC+sx9peLt/yCSoCX58vL7OVqvffTq1WWUtX19/f7Q3QNsBNJE44RmfucMu"
    "nQ8oFQQ0psJAOyLbMzXMoB3g/YdgsMWTZCI3n0tG7xKeDXIXUIOoA6G7RKokMGW5VCoJM/roqVrTaRCDj4A+NKpsfq/R5jXa/d4h"
    "NVCJ3W8f9nqHtCkBtFev9NotSo0X+MRrVnKgmTVfCdeUrHMW7qPBDWcN899/Ee+fDLbLfKGYAd1NJePRg53a7SkQ9fbdXaJQFKTb"
    "mn8D0Gp/TTEF0NhnVKlVartXp1KDKme8erVapfV69cMA2qT2xizKDqXdqlV2KAx10JjJFGrH0w17CU7pr+2ZzzXMn0iYFQlH71Pp"
    "Yunh9iabKUAUdrdLRE2G6fjMKuh0qvjMpOOgl7LfnxZe+Xzmi5GLZ+BRfMegHF4vnFe/e8npd58/+5L2+77jmPebr5jyw3f2jJy/"
    "IGb9tW1g2xiLWVBpMG314nC5A9G7X7n0jZCTWyGLitFEwN26v31/CZKmcq0wvahff2l9bav25wk1l7oA3UvzNhtYM+6QaKr3mZ57"
    "RDhbyAeB4+pla2s7eJfIFUpCvvETCWlSiUR0t1m2PLl8bYWuXQIRs+b+hCWyccjModSaNZdpKFr8bMkmm85fCnybu0wmkzkYlfHL"
    "dPa2GYfBQE0kcqlCKnd5eZkrFO6TqWypwqyfYcmswzZp0ahNnie7aie2iMwiWDlD7AQAJpgTpFymije3jYdvbshaxWUy8QsMdyIJ"
    "uHOFLFngodLVfiOj8zfgv5v0jTCbQ3qbzudyBDB87hNJsMpgLVpEfntTLOTvSUaCUAirlKpYMnO0HXxxHrmovkTOGQv6lVnJBTNB"
    "1qpA2GQFK58C3rgp0z/8UMqkC/l8SuDtAhBh6YGet8SIz86UyDAWJbqhNvWZHFjxBGRjpD6h8k0GfAlSUgRTplR5oocqeq7cEMaG"
    "KuliNlsuP6M2qQQc0YoJjP5lJM4xZ17F6jTPL7hSeag83JSyQrl5eHhA6IV2qsCOVEo3pJBlzwqx21TMzIwhLM5AxExSCReAYHbK"
    "oJWaWOUp75VObK93xYuU2rFZtsCA7MoC3Ytc9iefUtNa1WQTwni+w9RFTqcxt6DbNhNbMm0T8wMHY+lMb06Z8b+QIp/xKbmRQZx8"
    "xCYbt73BMSqWRizN3pKp9Vw+mSRPP/EdKs4dFmUFo1ZSP5LKXBMlP9CLrxIdyqwIsdkqbWdNGfMummD/95wqJrumba6VKPMHIVGK"
    "tnRijngbFJudLpGEKZI4lzCFmGlX3C5TT5z8zgw1UZbqe5nqL1xmKJ3kySzkinJvKcpA76extTb7cP1BN5xK+hVnjrUdiCIKwKIh"
    "wa/6SmZui4hFYiQy6Y1tUsC5TSPSUwjMnip+Lxe7fYPdy4XbUcO/8iDGbVlRtLlIcqGI2kHVTPBibZWkp4OlSJrNEmayexCmNysx"
    "20SoDFRED9M2s6Zshjab7Nxy5ls70bgkQsQlEjOJxlI7ITCXCS/aE4ERU02UqY5o16VprDgnRvS70hn1LK/RGXOU1Ub0JjgkSnak"
    "dwi+u2UE8+svVNYs5kc+4vc2/A7RsnsLWPk3tzdI05N0EIAxtxOCN4v0Thpm0xOW9s0kkgLpN3DJ6BxNtAvWRNliPAPgNi4EN/Al"
    "3Bx+kVV6u2zbEKF9UMYlfSOJjX383jX8L1ET7b1JbbfB/xoiYvxOUMlHLpjfEdkWDX7XyXxHUhj9RrgoXb1dMqHIaRbvFhTtSZLa"
    "Q8h4pVSOH2tfUZsXScXE7GPcii1mE4KEje90mF6r9FTXohdKaejtYU3eeSFzMo3d5400riZ5vLbI4qk2RwOXan+fWqSIebdBrNNI"
    "vBOf35n+jH67PEsevrx38zeKNOj/UblF/0vlVv6/TsigZdAyaBm0DFoGLYOWQcugZdAyaBm0DFoGLYOWQcugZdAyaBm0DFoGLYOW"
    "QcugZdAyaBm0DPr/B+j/AgWjLXlvJOGoAAAAAElFTkSuQmCC"
)

_REMOTE_HTML = r'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#000000">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="A Media Cronômetro">
<link rel="apple-touch-icon" href="/icon.png">
<link rel="icon" type="image/png" href="/icon.png">
<title>A Media Cronômetro — Controle Remoto</title>
<style>
  * { -webkit-box-sizing: border-box; -moz-box-sizing: border-box; box-sizing: border-box;
      -webkit-tap-highlight-color: transparent; }
  html, body { margin: 0; padding: 0; background: #000000; }
  body { color: #ffffff; font-family: Arial, Helvetica, sans-serif; text-align: center;
         padding: 14px 14px 28px; max-width: 560px; margin: 0 auto; }
  .logo { display: block; margin: 0 auto; width: 260px; max-width: 78%; height: auto; }
  .brand { font-size: 24px; font-weight: bold; letter-spacing: 2px; text-transform: uppercase; margin-top: 2px; }
  .brand .a { color: #ff8c00; } .brand .m { color: #4da3ff; } .brand .s { color: #bbbbbb; }
  .sub { color: #999999; font-size: 14px; margin-top: 4px; }
  #conn { display: inline-block; margin-top: 10px; font-size: 14px; font-weight: bold; padding: 5px 14px;
          border-radius: 999px; background: #2b2b10; color: #ffcc00; border: 1px solid #6e5c24; }
  #conn.ok { background: #10251c; color: #2ee6a8; border-color: #1d5c43; }
  #conn.off { background: #2b1010; color: #ff7b72; border-color: #6e2424; }
  #tempo { font-size: 96px; font-weight: bold; color: #00ffcc; line-height: 1.05; margin: 8px 0 0; }
  #tempo.warn { color: #ffcc00; }
  #tempo.danger, #tempo.expired { color: #ff4444; }
  #tempo.expired { -webkit-animation: pulse 1s ease-in-out infinite; animation: pulse 1s ease-in-out infinite; }
  @-webkit-keyframes pulse { 50% { opacity: .45; } }
  @keyframes pulse { 50% { opacity: .45; } }
  #relogio { font-size: 22px; font-weight: bold; color: #9db8d8; }
  #status { font-size: 16px; color: #cccccc; margin: 6px 0 14px; min-height: 22px; }
  #ajuda { display: none; text-align: left; background: #1a1408; border: 1px solid #6e5c24;
           border-radius: 14px; padding: 12px 16px; font-size: 15px; line-height: 1.55; color: #ffe9b0; margin: 0 0 14px; }
  .row { width: 100%; margin: 0 0 10px; }
  .row:after { content: ""; display: table; clear: both; }
  .c2 { float: left; width: 49%; margin-right: 2%; }
  .c2.last, .c4.last, .c3.last { margin-right: 0; }
  .c4 { float: left; width: 23.5%; margin-right: 2%; }
  .c3 { float: left; width: 32%; margin-right: 2%; }
  button { display: block; width: 100%; font-size: 19px; font-weight: bold; color: #ffffff;
           background: #16161d; border: 1px solid #2e2e3d; border-radius: 16px;
           padding: 18px 4px; min-height: 62px; cursor: pointer; font-family: Arial, Helvetica, sans-serif; }
  button:active { background: #262633; }
  button.big { background: #d83b01; border-color: #ff6a2b; font-size: 27px; padding: 22px 8px; min-height: 76px; }
  button.big.paused { background: #0a7d4f; border-color: #17b978; }
  button.active { background: #0a5d8f; border-color: #2b9fd8; }
  button.dangerBtn.active { background: #8f0a0a; border-color: #d82b2b; }
  button.sent { outline: 3px solid #00ffcc; }
  .label { text-align: left; color: #999999; font-size: 13px; font-weight: bold; letter-spacing: 1px;
           text-transform: uppercase; margin: 18px 2px 8px; }
  .custom label { display: block; font-size: 12px; color: #999999; font-weight: bold; margin-bottom: 4px; text-align: center; }
  input[type=number], input[type=text] { width: 100%; font-size: 22px; font-weight: bold; text-align: center;
    color: #ffffff; background: #16161d; border: 1px solid #2e2e3d; border-radius: 14px; padding: 14px 6px;
    font-family: Arial, Helvetica, sans-serif; }
  input[type=text] { text-align: left; font-size: 18px; padding: 16px 14px; margin-bottom: 10px; }
  #avisoAtual { font-size: 14px; color: #ffee88; min-height: 18px; margin-top: 8px; }
  .foot { margin-top: 24px; color: #888888; font-size: 13px; line-height: 1.5; }
  .swrow { width: 100%; margin: 0 0 8px; }
  .swrow:after { content: ""; display: table; clear: both; }
  button.sw { float: left; width: 11.1%; margin-right: 1.5%; min-height: 50px;
              padding: 0; border-radius: 12px; border: 2px solid #444455; }
  button.sw.last { margin-right: 0; }
  button.sw.sel { outline: 3px solid #ffffff; border-color: #ffffff; }
  .pickrow { width: 100%; margin: 0 0 6px; }
  .pickrow:after { content: ""; display: table; clear: both; }
  .picklab { float: left; width: 62%; text-align: left; font-size: 16px; color: #cccccc;
             padding-top: 14px; }
  .pickbox { float: left; width: 38%; }
  input[type=color] { width: 100%; height: 50px; background: #16161d;
                      border: 1px solid #2e2e3d; border-radius: 12px; padding: 4px; }
  .fontval { font-size: 22px; font-weight: bold; color: #ffffff; padding-top: 16px; }
  button.lang { font-size: 16px; padding: 14px 2px; min-height: 56px; }
</style>
</head>
<body>
<img class="logo" src="/icon.png" alt="A Media Presenter" width="260">
<div class="brand"><span class="a">A</span> <span class="m">Media</span> <span class="s">Cronômetro</span></div>
<div class="sub">Controle remoto — qualquer celular, qualquer navegador</div>
<div><span id="conn">&#9679; conectando&#8230;</span></div>
<div id="tempo">00:00</div>
<div id="relogio">--:--:--</div>
<div id="status">Conectando ao programa no computador&#8230;</div>
<div id="ajuda"><b>Não conectou ainda.</b> Confira:<br>
1. O celular está na <b>mesma rede Wi-Fi</b> do computador.<br>
2. O programa <b>A Media Cronômetro está aberto</b> no computador.<br>
3. Se o Windows perguntou sobre o firewall, toque em <b>Permitir acesso</b>.<br>
A página tenta reconectar sozinha a cada poucos segundos.</div>
<noscript><div style="background:#2b1010;border:1px solid #6e2424;border-radius:14px;padding:12px 16px;font-size:15px;">
Ative o JavaScript do navegador para usar os botões do controle remoto.</div></noscript>
<div class="row"><button id="btnPlay" class="big paused" onclick="send(this,'toggle')">&#9654; Iniciar</button></div>
<div class="row">
  <div class="c2"><button onclick="send(this,'reset')">&#8634; Zerar</button></div>
  <div class="c2 last"><button id="btnBlack" class="dangerBtn" onclick="send(this,'blackout')">&#9679; Blackout</button></div>
</div>
<div class="label">Ajustar tempo</div>
<div class="row">
  <div class="c4"><button onclick="send(this,'sub',{seconds:60})">&#8722;1 min</button></div>
  <div class="c4"><button onclick="send(this,'sub',{seconds:10})">&#8722;10 s</button></div>
  <div class="c4"><button onclick="send(this,'add',{seconds:10})">+10 s</button></div>
  <div class="c4 last"><button onclick="send(this,'add',{seconds:60})">+1 min</button></div>
</div>
<div class="label">Tempo pronto</div>
<div class="row">
  <div class="c3"><button onclick="send(this,'preset',{minutes:1})">1 min</button></div>
  <div class="c3"><button onclick="send(this,'preset',{minutes:3})">3 min</button></div>
  <div class="c3 last"><button onclick="send(this,'preset',{minutes:5})">5 min</button></div>
</div>
<div class="row">
  <div class="c3"><button onclick="send(this,'preset',{minutes:10})">10 min</button></div>
  <div class="c3"><button onclick="send(this,'preset',{minutes:15})">15 min</button></div>
  <div class="c3 last"><button onclick="send(this,'preset',{minutes:30})">30 min</button></div>
</div>
<div class="label">Tempo personalizado</div>
<div class="row custom">
  <div class="c3"><label for="inMin">minutos</label><input id="inMin" type="number" min="0" max="599" value="5"></div>
  <div class="c3"><label for="inSec">segundos</label><input id="inSec" type="number" min="0" max="59" value="0"></div>
  <div class="c3 last"><label>&nbsp;</label><button onclick="setCustom(this)">Aplicar</button></div>
</div>
<div class="label">Modo</div>
<div class="row">
  <div class="c2"><button id="btnDown" onclick="send(this,'mode',{value:'down'})">Regressiva</button></div>
  <div class="c2 last"><button id="btnUp" onclick="send(this,'mode',{value:'up'})">Progressiva</button></div>
</div>
<div class="label">Aviso no telão</div>
<input id="inAviso" type="text" placeholder="Escreva o aviso (ex.: Faltam 5 minutos)" maxlength="140">
<div class="row">
  <div class="c2"><button onclick="sendAviso(this)">Enviar aviso</button></div>
  <div class="c2 last"><button onclick="send(this,'aviso_hide')">Esconder aviso</button></div>
</div>
<div id="avisoAtual"></div>
<div class="label">Aparência</div>
<div class="label">Cor de fundo</div>
<div class="row">
  <div class="c2"><button id="btnBgSingle" onclick="setBgMode(this,'single')">1 cor</button></div>
  <div class="c2 last"><button id="btnBgDual" onclick="setBgMode(this,'dual')">2 cores (metade/metade)</button></div>
</div>
<div class="label">Cor de cima</div>
<div class="swrow">
  <button class="sw" title="Preto" aria-label="Preto" data-target="bg_top" data-color="#000000" style="background:#000000" onclick="sendColor(this,'bg_top','#000000')">&nbsp;</button>
  <button class="sw" title="Branco" aria-label="Branco" data-target="bg_top" data-color="#FFFFFF" style="background:#FFFFFF" onclick="sendColor(this,'bg_top','#FFFFFF')">&nbsp;</button>
  <button class="sw" title="Vermelho" aria-label="Vermelho" data-target="bg_top" data-color="#FF2222" style="background:#FF2222" onclick="sendColor(this,'bg_top','#FF2222')">&nbsp;</button>
  <button class="sw" title="Laranja" aria-label="Laranja" data-target="bg_top" data-color="#FF8C00" style="background:#FF8C00" onclick="sendColor(this,'bg_top','#FF8C00')">&nbsp;</button>
  <button class="sw" title="Amarelo" aria-label="Amarelo" data-target="bg_top" data-color="#FFEE00" style="background:#FFEE00" onclick="sendColor(this,'bg_top','#FFEE00')">&nbsp;</button>
  <button class="sw" title="Verde" aria-label="Verde" data-target="bg_top" data-color="#00CC66" style="background:#00CC66" onclick="sendColor(this,'bg_top','#00CC66')">&nbsp;</button>
  <button class="sw" title="Azul" aria-label="Azul" data-target="bg_top" data-color="#2266FF" style="background:#2266FF" onclick="sendColor(this,'bg_top','#2266FF')">&nbsp;</button>
  <button class="sw last" title="Roxo" aria-label="Roxo" data-target="bg_top" data-color="#8833FF" style="background:#8833FF" onclick="sendColor(this,'bg_top','#8833FF')">&nbsp;</button>
</div>
<div class="pickrow"><div class="picklab">Outra cor de cima:</div>
<div class="pickbox"><input id="pickBg" type="color" value="#000000" onchange="pickColor(this,'bg_top')"></div></div>
<div class="label">Cor de baixo (liga as 2 cores)</div>
<div class="swrow">
  <button class="sw" title="Preto" aria-label="Preto" data-target="bg_bottom" data-color="#000000" style="background:#000000" onclick="sendColor(this,'bg_bottom','#000000')">&nbsp;</button>
  <button class="sw" title="Branco" aria-label="Branco" data-target="bg_bottom" data-color="#FFFFFF" style="background:#FFFFFF" onclick="sendColor(this,'bg_bottom','#FFFFFF')">&nbsp;</button>
  <button class="sw" title="Vermelho" aria-label="Vermelho" data-target="bg_bottom" data-color="#FF2222" style="background:#FF2222" onclick="sendColor(this,'bg_bottom','#FF2222')">&nbsp;</button>
  <button class="sw" title="Laranja" aria-label="Laranja" data-target="bg_bottom" data-color="#FF8C00" style="background:#FF8C00" onclick="sendColor(this,'bg_bottom','#FF8C00')">&nbsp;</button>
  <button class="sw" title="Amarelo" aria-label="Amarelo" data-target="bg_bottom" data-color="#FFEE00" style="background:#FFEE00" onclick="sendColor(this,'bg_bottom','#FFEE00')">&nbsp;</button>
  <button class="sw" title="Verde" aria-label="Verde" data-target="bg_bottom" data-color="#00CC66" style="background:#00CC66" onclick="sendColor(this,'bg_bottom','#00CC66')">&nbsp;</button>
  <button class="sw" title="Azul" aria-label="Azul" data-target="bg_bottom" data-color="#2266FF" style="background:#2266FF" onclick="sendColor(this,'bg_bottom','#2266FF')">&nbsp;</button>
  <button class="sw last" title="Roxo" aria-label="Roxo" data-target="bg_bottom" data-color="#8833FF" style="background:#8833FF" onclick="sendColor(this,'bg_bottom','#8833FF')">&nbsp;</button>
</div>
<div class="pickrow"><div class="picklab">Outra cor de baixo:</div>
<div class="pickbox"><input id="pickBgBottom" type="color" value="#111111" onchange="pickColor(this,'bg_bottom')"></div></div>
<div class="label">Cor do número</div>
<div class="swrow">
  <button class="sw" title="Preto" aria-label="Preto" data-target="number" data-color="#000000" style="background:#000000" onclick="sendColor(this,'number','#000000')">&nbsp;</button>
  <button class="sw" title="Branco" aria-label="Branco" data-target="number" data-color="#FFFFFF" style="background:#FFFFFF" onclick="sendColor(this,'number','#FFFFFF')">&nbsp;</button>
  <button class="sw" title="Vermelho" aria-label="Vermelho" data-target="number" data-color="#FF2222" style="background:#FF2222" onclick="sendColor(this,'number','#FF2222')">&nbsp;</button>
  <button class="sw" title="Laranja" aria-label="Laranja" data-target="number" data-color="#FF8C00" style="background:#FF8C00" onclick="sendColor(this,'number','#FF8C00')">&nbsp;</button>
  <button class="sw" title="Amarelo" aria-label="Amarelo" data-target="number" data-color="#FFEE00" style="background:#FFEE00" onclick="sendColor(this,'number','#FFEE00')">&nbsp;</button>
  <button class="sw" title="Verde" aria-label="Verde" data-target="number" data-color="#00CC66" style="background:#00CC66" onclick="sendColor(this,'number','#00CC66')">&nbsp;</button>
  <button class="sw" title="Azul" aria-label="Azul" data-target="number" data-color="#2266FF" style="background:#2266FF" onclick="sendColor(this,'number','#2266FF')">&nbsp;</button>
  <button class="sw last" title="Roxo" aria-label="Roxo" data-target="number" data-color="#8833FF" style="background:#8833FF" onclick="sendColor(this,'number','#8833FF')">&nbsp;</button>
</div>
<div class="pickrow"><div class="picklab">Outra cor do número:</div>
<div class="pickbox"><input id="pickNumber" type="color" value="#00ffcc" onchange="pickColor(this,'number')"></div></div>
<div class="label">Cor da escrita do aviso</div>
<div class="swrow">
  <button class="sw" title="Preto" aria-label="Preto" data-target="aviso" data-color="#000000" style="background:#000000" onclick="sendColor(this,'aviso','#000000')">&nbsp;</button>
  <button class="sw" title="Branco" aria-label="Branco" data-target="aviso" data-color="#FFFFFF" style="background:#FFFFFF" onclick="sendColor(this,'aviso','#FFFFFF')">&nbsp;</button>
  <button class="sw" title="Vermelho" aria-label="Vermelho" data-target="aviso" data-color="#FF2222" style="background:#FF2222" onclick="sendColor(this,'aviso','#FF2222')">&nbsp;</button>
  <button class="sw" title="Laranja" aria-label="Laranja" data-target="aviso" data-color="#FF8C00" style="background:#FF8C00" onclick="sendColor(this,'aviso','#FF8C00')">&nbsp;</button>
  <button class="sw" title="Amarelo" aria-label="Amarelo" data-target="aviso" data-color="#FFEE00" style="background:#FFEE00" onclick="sendColor(this,'aviso','#FFEE00')">&nbsp;</button>
  <button class="sw" title="Verde" aria-label="Verde" data-target="aviso" data-color="#00CC66" style="background:#00CC66" onclick="sendColor(this,'aviso','#00CC66')">&nbsp;</button>
  <button class="sw" title="Azul" aria-label="Azul" data-target="aviso" data-color="#2266FF" style="background:#2266FF" onclick="sendColor(this,'aviso','#2266FF')">&nbsp;</button>
  <button class="sw last" title="Roxo" aria-label="Roxo" data-target="aviso" data-color="#8833FF" style="background:#8833FF" onclick="sendColor(this,'aviso','#8833FF')">&nbsp;</button>
</div>
<div class="pickrow"><div class="picklab">Outra cor do aviso:</div>
<div class="pickbox"><input id="pickAviso" type="color" value="#ffee88" onchange="pickColor(this,'aviso')"></div></div>
<div class="label">Tamanho das fontes</div>
<div class="row">
  <div class="c3"><button onclick="fontStep(this,'number',-20)">&#8722;</button></div>
  <div class="c3"><div class="fontval">Número <span id="fontNumberVal">--</span></div></div>
  <div class="c3 last"><button onclick="fontStep(this,'number',20)">+</button></div>
</div>
<div class="row">
  <div class="c3"><button onclick="fontStep(this,'aviso',-10)">&#8722;</button></div>
  <div class="c3"><div class="fontval">Aviso <span id="fontAvisoVal">--</span></div></div>
  <div class="c3 last"><button onclick="fontStep(this,'aviso',10)">+</button></div>
</div>
<div class="label">Linguagem da escrita (aviso)</div>
<div id="langAtual" style="font-size:16px;color:#cccccc;margin-bottom:8px;">Idioma atual: --</div>
<div class="row">
  <div class="c4"><button class="lang" data-lang="pt" onclick="setLang(this,'pt')">Português</button></div>
  <div class="c4"><button class="lang" data-lang="en" onclick="setLang(this,'en')">English</button></div>
  <div class="c4"><button class="lang" data-lang="es" onclick="setLang(this,'es')">Español</button></div>
  <div class="c4 last"><button class="lang" data-lang="fr" onclick="setLang(this,'fr')">Français</button></div>
</div>
<div class="row">
  <div class="c3"><button class="lang" data-lang="de" onclick="setLang(this,'de')">Deutsch</button></div>
  <div class="c3"><button class="lang" data-lang="it" onclick="setLang(this,'it')">Italiano</button></div>
  <div class="c3 last"><button class="lang" data-lang="zh" onclick="setLang(this,'zh')">中文</button></div>
</div>
<div class="foot">Controle remoto do A Media Presenter na mesma rede Wi-Fi — funciona em
iPhone, Android e qualquer navegador (Safari, Chrome, Samsung Internet, Firefox).<br>
Dica: use <b>Adicionar à Tela de Início</b> no menu do navegador para virar um app.</div>
<script>
  // ES5 + XMLHttpRequest de propósito: funciona em navegadores móveis
  // antigos e novos. Nada aqui pode apagar a página se algo falhar.
  function el(id) { return document.getElementById(id); }
  function hasClass(e, c) { return (' ' + e.className + ' ').indexOf(' ' + c + ' ') >= 0; }
  function addClass(e, c) { if (!hasClass(e, c)) e.className = (e.className + ' ' + c).replace(/^\s+/, ''); }
  function removeClass(e, c) {
    e.className = (' ' + e.className + ' ').replace(' ' + c + ' ', ' ').replace(/^\s+|\s+$/g, '');
  }
  function setClass(e, c, on) { if (on) addClass(e, c); else removeClass(e, c); }
  function flash(btn) {
    if (!btn) return;
    addClass(btn, 'sent');
    setTimeout(function () { removeClass(btn, 'sent'); }, 350);
  }
  function xhr(method, url, body, done) {
    var x;
    try { x = new XMLHttpRequest(); } catch (e) { done(false, null); return; }
    var finished = false;
    var timer = setTimeout(function () {
      if (!finished) { finished = true; try { x.abort(); } catch (e2) {} done(false, null); }
    }, 4000);
    x.onreadystatechange = function () {
      if (x.readyState !== 4 || finished) return;
      finished = true;
      clearTimeout(timer);
      if (x.status >= 200 && x.status < 300) done(true, x.responseText);
      else done(false, null);
    };
    try {
      x.open(method, url, true);
      if (body !== null) x.setRequestHeader('Content-Type', 'application/json');
      x.send(body);
    } catch (e3) {
      if (!finished) { finished = true; clearTimeout(timer); done(false, null); }
    }
  }
  function send(btn, cmd, extra) {
    flash(btn);
    var payload = {cmd: cmd};
    if (extra) { for (var k in extra) { if (extra.hasOwnProperty(k)) payload[k] = extra[k]; } }
    xhr('POST', '/api/cmd', JSON.stringify(payload), function (ok) {
      if (ok) refresh(); else setConn(false);
    });
  }
  function setCustom(btn) {
    var m = parseInt(el('inMin').value, 10); if (isNaN(m)) m = 0;
    var s = parseInt(el('inSec').value, 10); if (isNaN(s)) s = 0;
    m = Math.max(0, Math.min(599, m));
    s = Math.max(0, Math.min(59, s));
    send(btn, 'set', {minutes: m, seconds: s});
  }
  function trimText(t) { return t.replace(/^\s+|\s+$/g, ''); }
  function sendAviso(btn) {
    var t = trimText(el('inAviso').value);
    if (!t) { el('inAviso').focus(); return; }
    send(btn, 'aviso', {text: t});
  }
  function sendColor(btn, target, value) {
    send(btn, 'color', {target: target, value: value});
  }
  function pickColor(input, target) {
    send(null, 'color', {target: target, value: input.value});
  }
  function fontStep(btn, target, delta) {
    send(btn, 'font', {target: target, delta: delta});
  }
  function setBgMode(btn, mode) {
    send(btn, 'bg_mode', {value: mode});
  }
  function setLang(btn, code) {
    send(btn, 'aviso_lang', {value: code});
  }
  function syncAppearance(s) {
    var cur = {bg_top: s.bg_color, bg_bottom: s.bg_color_bottom, number: s.number_color, aviso: s.aviso_color};
    var btns = document.getElementsByTagName('button');
    var i, b, t;
    for (i = 0; i < btns.length; i++) {
      b = btns[i];
      t = b.getAttribute('data-target');
      if (t && cur[t]) {
        setClass(b, 'sel', (b.getAttribute('data-color') || '').toLowerCase() ===
                 String(cur[t]).toLowerCase());
      }
      if (b.getAttribute('data-lang')) {
        setClass(b, 'active', b.getAttribute('data-lang') === s.aviso_lang);
      }
    }
    if (s.bg_color) el('pickBg').value = s.bg_color;
    if (s.bg_color_bottom) el('pickBgBottom').value = s.bg_color_bottom;
    setClass(el('btnBgDual'), 'active', !!s.bg_dual);
    setClass(el('btnBgSingle'), 'active', !s.bg_dual);
    if (s.number_color) el('pickNumber').value = s.number_color;
    if (s.aviso_color) el('pickAviso').value = s.aviso_color;
    if (s.font_number) el('fontNumberVal').innerHTML = s.font_number + ' px';
    if (s.font_aviso) el('fontAvisoVal').innerHTML = s.font_aviso + ' px';
    if (s.aviso_lang_name) {
      el('langAtual').innerHTML = 'Idioma atual: <b>' + s.aviso_lang_name + '</b>';
    }
  }
  var fails = 0;
  function setConn(ok) {
    var c = el('conn');
    if (ok) {
      fails = 0;
      c.innerHTML = '&#9679; conectado';
      c.className = 'ok';
      el('ajuda').style.display = 'none';
    } else {
      fails++;
      c.innerHTML = '&#9679; sem conexão — tentando de novo&#8230;';
      c.className = 'off';
      el('status').innerHTML = 'Sem conexão com o programa. Tentando reconectar&#8230;';
      if (fails >= 2) el('ajuda').style.display = 'block';
    }
  }
  function refresh() {
    xhr('GET', '/api/state?t=' + (new Date()).getTime(), null, function (ok, text) {
      if (!ok) { setConn(false); return; }
      var s;
      try { s = JSON.parse(text); } catch (e) { setConn(false); return; }
      setConn(true);
      var tempo = el('tempo');
      tempo.innerHTML = s.text || '00:00';
      tempo.className = s.expired ? 'expired' : (s.level === 'danger' ? 'danger' : (s.level === 'warn' ? 'warn' : ''));
      el('relogio').innerHTML = s.clock || '';
      var st = '<b>' + (s.expired ? 'TEMPO ESGOTADO' : (s.running ? 'Rodando' : 'Pausado')) + '</b> &#183; ' +
        (s.count_down ? 'Regressiva' : 'Progressiva');
      if (s.blackout) st += ' &#183; <b style="color:#ff7b72">BLACKOUT</b>';
      el('status').innerHTML = st;
      var bp = el('btnPlay');
      bp.innerHTML = s.running ? '&#10073;&#10073; Pausar' : '&#9654; Iniciar';
      setClass(bp, 'paused', !s.running);
      setClass(el('btnBlack'), 'active', !!s.blackout);
      setClass(el('btnDown'), 'active', !!s.count_down);
      setClass(el('btnUp'), 'active', !s.count_down);
      el('avisoAtual').innerHTML =
        (s.aviso_active && s.aviso_text) ? 'Aviso no telão: ' + s.aviso_text : '';
      syncAppearance(s);
    });
  }
  function loop() {
    refresh();
    setTimeout(loop, document.hidden ? 2000 : 450);
  }
  if (document.addEventListener) {
    document.addEventListener('visibilitychange', function () { if (!document.hidden) refresh(); }, false);
  }
  loop();
</script>
</body>
</html>
'''

# --- QR code mínimo embutido (byte mode, correção M, versões 1–6) ---------
# Suficiente para o endereço do remoto (http://192.168.x.x:8765). Evita
# depender de biblioteca externa no build. Retorna matriz de módulos
# (True = preto) ou None se o texto não couber.
_QR_M_TABLE = {  # versão: (codewords totais, EC por bloco, nº de blocos)
    1: (26, 10, 1), 2: (44, 16, 1), 3: (70, 26, 1),
    4: (100, 18, 2), 5: (134, 24, 2), 6: (172, 16, 4),
}
_QR_ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34]}
_QR_GF_EXP = [0] * 512
_QR_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _QR_GF_EXP[_i] = _x
    _QR_GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _QR_GF_EXP[_i] = _QR_GF_EXP[_i - 255]


def _qr_rs_divisor(degree):
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(len(result)):
            result[j] = _QR_GF_EXP[(_QR_GF_LOG[result[j]] + _QR_GF_LOG[root]) % 255] if result[j] else 0
            if j + 1 < len(result):
                result[j] ^= result[j + 1]
        root = _QR_GF_EXP[(_QR_GF_LOG[root] + 1) % 255]
    return result


def _qr_rs_remainder(data, divisor):
    result = [0] * len(divisor)
    for b in data:
        factor = b ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            if coef and factor:
                result[i] ^= _QR_GF_EXP[(_QR_GF_LOG[coef] + _QR_GF_LOG[factor]) % 255]
    return result


def _qr_matrix(text):
    data = text.encode("utf-8")
    version = None
    for v in range(1, 7):
        total, ec, blocks = _QR_M_TABLE[v]
        if 4 + 8 + 8 * len(data) <= (total - ec * blocks) * 8:
            version = v
            break
    if version is None:
        return None
    total, ec_len, nblocks = _QR_M_TABLE[version]
    data_cw = total - ec_len * nblocks
    bits = []
    def put(val, n):
        for i in range(n - 1, -1, -1):
            bits.append((val >> i) & 1)
    put(0b0100, 4)          # byte mode
    put(len(data), 8)
    for b in data:
        put(b, 8)
    capacity = data_cw * 8
    put(0, min(4, capacity - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    pad = (0xEC, 0x11)
    i = 0
    while len(bits) < capacity:
        put(pad[i % 2], 8)
        i += 1
    codewords = []
    for i in range(0, capacity, 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        codewords.append(byte)
    # blocos iguais (válido para M nas versões 1–6) + intercalação
    per_block = data_cw // nblocks
    blocks = [codewords[i * per_block:(i + 1) * per_block] for i in range(nblocks)]
    divisor = _qr_rs_divisor(ec_len)
    ecs = [_qr_rs_remainder(b, divisor) for b in blocks]
    final = []
    for i in range(per_block):
        for b in blocks:
            final.append(b[i])
    for i in range(ec_len):
        for e in ecs:
            final.append(e[i])
    size = version * 4 + 17
    mod = [[None] * size for _ in range(size)]
    def set_mod(x, y, val):
        if 0 <= x < size and 0 <= y < size:
            mod[y][x] = val
    # padrões de posição + separadores
    for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist = max(abs(dx), abs(dy))
                set_mod(cx + dx, cy + dy, dist != 2 and dist != 4)
    # alinhamento
    centers = _QR_ALIGN[version]
    for cy in centers:
        for cx in centers:
            if mod[cy][cx] is not None:
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    set_mod(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)
    # temporização
    for i in range(size):
        if mod[6][i] is None:
            mod[6][i] = i % 2 == 0
        if mod[i][6] is None:
            mod[i][6] = i % 2 == 0
    # reserva da informação de formato + módulo escuro
    for i in range(9):
        if mod[8][i] is None:
            mod[8][i] = False
        if mod[i][8] is None:
            mod[i][8] = False
    for i in range(8):
        if mod[8][size - 1 - i] is None:
            mod[8][size - 1 - i] = False
        if mod[size - 1 - i][8] is None:
            mod[size - 1 - i][8] = False
    mod[size - 8][8] = True
    # dados em zigue-zague, máscara 0 ((linha+coluna) par)
    data_bits = []
    for byte in final:
        for i in range(7, -1, -1):
            data_bits.append((byte >> i) & 1)
    data_bits += [0] * (0 if version == 1 else 7)  # remainder bits
    idx = 0
    col = size - 1
    upward = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for row in rows:
            for c in (col, col - 1):
                if mod[row][c] is None:
                    bit = data_bits[idx] if idx < len(data_bits) else 0
                    idx += 1
                    if (row + c) % 2 == 0:
                        bit ^= 1
                    mod[row][c] = bool(bit)
        col -= 2
        upward = not upward
    # informação de formato: nível M (00) + máscara 0, BCH + máscara fixa
    fmt_data = (0b00 << 3) | 0
    rem = fmt_data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    fmt = ((fmt_data << 10) | (rem & 0x3FF)) ^ 0x5412
    def fmt_bit(i):
        return ((fmt >> i) & 1) == 1
    for i in range(6):
        mod[i][8] = fmt_bit(i)
    mod[7][8] = fmt_bit(6)
    mod[8][8] = fmt_bit(7)
    mod[8][7] = fmt_bit(8)
    for i in range(9, 15):
        mod[8][14 - i] = fmt_bit(i)
    for i in range(8):
        mod[8][size - 1 - i] = fmt_bit(i)
    for i in range(8, 15):
        mod[size - 15 + i][8] = fmt_bit(i)
    mod[size - 8][8] = True
    return [[bool(v) for v in row] for row in mod]


class _RemoteHandler(BaseHTTPRequestHandler):
    """Servidor do controle remoto: página + ícone + API JSON na rede local."""

    def log_message(self, *args):
        pass

    def _send(self, body, content_type, code=200):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, data, code=200):
        self._send(json.dumps(data, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8", code)

    def do_GET(self):
        app = getattr(self.server, "app", None)
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send(_REMOTE_HTML.encode("utf-8"), "text/html; charset=utf-8")
        elif path in ("/icon.png", "/apple-touch-icon.png", "/favicon.ico"):
            import base64 as _b64
            self._send(_b64.b64decode(_REMOTE_ICON_B64), "image/png")
        elif path == "/api/state":
            if app is None:
                self._send_json({"error": "app indisponível"}, 503)
            else:
                self._send_json(app._remote_state())
        else:
            self._send_json({"error": "não encontrado"}, 404)

    def do_POST(self):
        app = getattr(self.server, "app", None)
        if self.path.split("?", 1)[0] != "/api/cmd" or app is None:
            self._send_json({"error": "não encontrado"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 65536:
                raise ValueError("grande demais")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            cmd = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json({"error": "comando inválido"}, 400)
            return
        try:
            app._remote_cmd_queue.put(cmd)
            self._send_json({"ok": True})
        except Exception:
            self._send_json({"error": "fila indisponível"}, 503)


class CronometroApp(QMainWindow):
    # v1.8.0: sinais do motor GPU (backend -> GUI, queued)
    _gpu_frame_signal = Signal()
    _gpu_first_signal = Signal(str, int, int, int)
    COLORS = [
        "#00FFCC", "#FFFFFF", "#FFCC00", "#FF4444", "#66B2FF",
        "#FF66CC", "#AAFF66", "#FF8800", "#CC99FF", "#00E5FF",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"A Media Presenter — Cronômetro & Relógio  v{APP_VERSION}")
        self.resize(1440, 900)
        # v1.2.0: no macOS abre em janela (~50% da tela, lado a lado) para
        # os painéis não cortarem; no Windows/Linux mantém maximizado.
        self._restored_maximized = True  # v1.3.1: abre maximizado (tela cheia)
        try:
            self.setStyleSheet(APP_CONTROL_QSS)
        except Exception:
            pass

        self.total_seconds = 0
        self.running = False
        self.count_down = False
        self.show_crono = True
        self.show_clock = True
        self.color_crono = "#00FFCC"
        self._user_color_crono = "#00FFCC"
        self.color_clock = "#FFFFFF"
        # Cronômetro centralizado e expandido (proporcional ao canvas 1080p)
        self.font_crono = 380
        self.font_clock = 80
        self.pos_crono = (0.50, 0.48)
        # Relógio abaixo do centro (entre cronômetro e aviso quando aviso ativo)
        self.pos_clock = (0.50, 0.72)
        # posição salva do cronômetro antes do aviso subir para o topo
        self._pos_crono_before_aviso = None
        self._color_idx_crono = 0
        self._color_idx_clock = 0
        self._blackout = False
        self.expired_active = False
        self.auto_expired_screen = True
        self.overtime_seconds = 0.0   # tempo excedente após zerar (crescente)
        self.overtime_running = False
        self.aviso_active = False
        self.aviso_text = "AVISO"
        # Aviso no rodapé, um pouco maior por padrão
        self.aviso_font = 120
        self.aviso_color = "#FFEE88"
        self.pos_aviso = (0.50, 0.88)
        self.aviso_lang = "pt"  # idioma SÓ do aviso (independente do dia da semana)
        self.aviso_presets = {}  # { "pt": [frases...], "en": [...], ... }
        self.aviso_texts = {}    # texto atual do aviso por idioma
        self.footer_cap_lang = "pt"
        self.footer_cap_texts = {}  # texto captura por idioma
        self.footer_cap_presets = {}  # presets do texto captura por idioma
        _dd = _app_data_dir()
        self._footer_cap_presets_path = _dd / "footer_cap_presets.json"
        self._aviso_texts_path = _dd / "aviso_texts.json"
        self._footer_cap_texts_path = _dd / "footer_cap_texts.json"
        self._lang_switch_lock = False
        self._aviso_presets_path = _app_data_dir() / "aviso_presets.json"
        # rodapé editável (sobre qualquer mídia / fundo / cena)
        # rodapé do PVW principal (cronômetro) — independente da captura
        self.footer_active = False
        self.footer_text = ""
        self.footer_font = 42
        self.footer_color = "#FFFFFF"
        self.pos_footer = (0.50, 0.94)
        # texto/rodapé SÓ da captura (independente)
        self.footer_cap_active = False
        self.footer_cap_text = ""
        self.footer_cap_font = 42
        self.footer_cap_color = "#FFFFFF"
        self.pos_footer_cap = (0.50, 0.94)
        self.footer_cap_family = "Segoe UI"
        self.footer_cap_bold = True
        self.footer_cap_italic = False
        self.footer_cap_underline = False
        self.footer_cap_align = "center"  # left | center | right
        # enquadramento telão 1080p
        self.output_fill_mode = "fit"   # fit | fill | stretch
        self.cap_fill_mode = "fill"
        self.bg_video_loop = False  # desmarcado: vídeo para no fim
        self.cap_volume = 80  # 0–100
        self.cap_muted = False
        self._vu_level = 0.0
        # cores automáticas do regressivo (20 min amarelo / 10 min vermelho)
        self._auto_warn_color = True
        self._user_color_crono = "#00FFCC"
        # fundo dos painéis A (cronômetro) e C (dia/data/hora)
        # Painel A: duas faixas horizontais (topo = cronômetro, baixo = frase/aviso)
        self.bg_color_a = "#000000"       # faixa superior
        self.bg_color_a_bottom = "#111111"  # faixa inferior
        self.bg_split_a = 0.72            # 0–1: onde termina o topo (ex.: 0.72 = 72% cima)
        self.bg_dual_a = False            # liga/desliga duas cores
        self.bg_color_c = "#000000"
        self.bg_color_c_bottom = "#111111"
        self.bg_split_c = 0.72
        self.bg_dual_c = False
        # imagem de fundo opcional do Painel C
        self.bg_image_c_path = None
        self.bg_image_c = None  # QImage
        # v1.7.0: fundo abstrato animado do Monitor C (procedural,
        # fundo preto, atrás da escrita; desligado = custo zero)
        self.bg_c_anim_on = False
        self.bg_c_anim_kind = BG_C_PATTERNS[0][0]
        self.bg_c_anim_intensity = 55    # 10..100 (discrição)
        self.bg_c_anim_speed = 160       # v1.7.1: 50..300% do movimento
        self._bg_c_anim_frame = None     # QImage 960x540 cacheado
        self._bg_c_anim_t0 = 0.0
        self._bg_c_anim_accum = 0.0      # tempo visual acumulado
        self._bg_c_anim_last = 0.0
        self._bg_c_anim_timer = None     # criado no _build_ui/_wire
        self.outputs = {}
        self.weekday_outputs = {}
        # v1.6.3: telas desligadas individualmente pelo botão amarelo/
        # vermelho debaixo de cada "→ Telão" (chave -> desligada?)
        self._screen_off = {"crono": False, "clock": False, "both": False,
                            "cap": False, "weekday": False}
        self._screen_off_btns = {}
        self.weekday_blackout = False
        self._cap_blackout = False  # blackout individual do B
        self.weekday_color = "#FFCC66"        # cor do DIA
        self.weekday_date_color = "#FFCC66"   # v1.7.1: cor da DATA
        self.weekday_time_color = "#FFCC66"   # v1.7.1: cor do RELÓGIO
        self.weekday_font_size = 120
        self.weekday_font_family = "Segoe UI"
        self.weekday_bold = True
        self.weekday_italic = False
        self.pos_weekday = (0.50, 0.42)       # nome do dia
        self.pos_weekday_date = (0.50, 0.58)  # data (independente)
        self.pos_weekday_time = (0.50, 0.72)  # hora (independente)
        self.weekday_show_name = True         # mostrar/ocultar nome do dia
        self.weekday_show_date = False
        self.weekday_show_time = False
        self.weekday_date_size = 56
        self.weekday_time_size = 64
        # Texto livre no Painel C (mesmas atribuições do texto da captura / Painel B)
        self.weekday_text_active = False
        self.weekday_text_content = ""
        self.weekday_text_font = 48
        self.weekday_text_color = "#FFEE88"
        self.pos_weekday_text = (0.50, 0.88)
        self.weekday_text_family = "Segoe UI"
        self.weekday_text_bold = True
        self.weekday_text_italic = False
        self.weekday_text_underline = False
        self.weekday_text_align = "center"
        self._color_idx_weekday = 3
        self.ui_lang = "pt"
        self._active_proj_btns = set()
        self._cam_device_sig = None  # assinatura da lista de câmeras (hot-plug)
        self._audio_device_sig = None

        # Captura 1080p + overlay (ajuste INDEPENDENTE do telão só-cronômetro)
        self.capture = CaptureStage()
        self.capture_outputs = {}
        self._gpu_init_state()  # v1.8.0 motor GPU Monitor B
        self._slide_timer = QTimer(self)
        self._slide_timer.setSingleShot(False)
        self._slide_timer.timeout.connect(self._slideshow_tick)
        self._slide_fade_timer = QTimer(self)
        self._slide_fade_timer.setInterval(33)  # ~30 fps
        self._slide_fade_timer.timeout.connect(self._slideshow_fade_step)
        self._camera = None
        self._cam_session = None
        self._cam_sink = None
        self._cap_player = None
        self._cap_player2 = None
        self._cap_vsink2 = None
        self._cap_audio2 = None
        self._last_vid_frame_t = 0.0
        self._last_vid2_frame_t = 0.0
        self._vid_busy = False
        self._vid2_busy = False
        self._cam_busy = False
        self._last_cam_frame_t = 0.0
        self._paint_cap_busy = False
        self._cap_skip_frames = 0
        self._cap_audio = None
        self._cap_vsink = None
        self._cap_movie = None
        # v1.6.0: players do mosaico (2, independentes dos da captura)
        # + motor dedicado (thread própria, criado sob demanda)
        self._mosaic_players = [None, None]
        self._mosaic_sinks = [None, None]
        self._mosaic_audios = [None, None]
        self._mosaic_load_seq = [0, 0]  # cancela abertura pendente
        self._mosaic_end_guard = [None, None]  # anti-duplo-fim
        # v1.7.2: watchdog da sequência/loop (100 ms): posição
        # anterior + início de cada vertical, para detectar fim
        # mesmo quando o backend não avisa (ver _mosaic_watchdog)
        self._mosaic_prev_pos = [0, 0]
        self._mosaic_started_t = [0.0, 0.0]
        self._mosaic_watch_timer = QTimer(self)
        self._mosaic_watch_timer.setInterval(100)
        self._mosaic_watch_timer.timeout.connect(self._mosaic_watchdog)
        self._mosaic_watch_timer.start()
        self._mosaic_engine = None
        self._mosaic_thread = None
        self._mosaic_heavy_warned = [False, False]
        self._mosaic_lane_gen = [0, 0]
        self._mosaic_normalize_state()
        self._mosaic_repaint_timer = QTimer(self)
        self._mosaic_repaint_timer.setSingleShot(True)
        self._mosaic_repaint_timer.setInterval(MOSAIC_REPAINT_DT_MS)
        self._mosaic_repaint_timer.timeout.connect(self._mosaic_do_repaint)
        # v1.7.0: sequência de fotos da vertical 3 (1-10 s/foto);
        # só anda com mosaico ligado, vertical visível e >1 foto
        self._mosaic_panel_timer = QTimer(self)
        self._mosaic_panel_timer.setInterval(1000)
        self._mosaic_panel_timer.timeout.connect(
            self._mosaic_panel_slideshow_tick)
        self._mosaic_panel_timer.timeout.connect(self._perf_diag_tick)
        self._mosaic_panel_timer.start()
        self._mosaic_panel_cache = {}    # path -> QImage reduzida
        # posição/fonte/cor só do overlay sobre a captura (não mexe no telão crono)
        self.pos_crono_cap = (0.50, 0.42)
        self.pos_clock_cap = (0.50, 0.68)
        self.font_crono_cap = 140
        self.font_clock_cap = 72
        self.color_crono_cap = "#00FFCC"
        self.color_clock_cap = "#FFFFFF"
        # cronômetro SÓ do overlay na captura (valor independente do principal)
        self.total_seconds_cap = 0
        self.count_down_cap = True  # regressivo por padrão (UI simplificada)
        self.running_cap = False
        self.expired_cap_active = False
        self.overtime_seconds_cap = 0.0
        self.overtime_running_cap = False
        self.auto_expired_cap = True
        self._user_color_crono_cap = "#00FFCC"
        self._vid_dur_cache = {}  # path -> seconds
        # v1.6.2: motor de frames da captura + probe assíncrono de
        # duração + estado de carregamento do vídeo sobre/fila
        self._cap_engine = None
        self._cap_thread = None
        self._cap_gen = {0: 0, 1: 0, 2: 0}
        self._dur_probe_queue = []
        self._dur_probe_current = None
        self._dur_probe_player = None
        self._dur_probe_timer = None
        self._vid2_loading = False       # aguardando 1º frame
        self._vid2_want_play = False     # autoplay ao chegar o frame
        self._vid2_heavy_warned = False
        self._bg_loading = False
        self._bg_heavy_warned = False

        self._build_ui()
        # motor do mosaico pré-criado: inserir o 1º vídeo não paga
        # o custo de subir a thread na hora do clique
        QTimer.singleShot(600, self._mosaic_engine_ensure)
        QTimer.singleShot(650, self._cap_engine_ensure)
        try:
            self._refill_monitors()
        except Exception:
            pass
        self._wire()
        try:
            self._mosaic_refresh_ui()  # rótulos de posição/fila
        except Exception:
            pass
        self.atualizar_texto_cronometro()
        try:
            self._weekday_compose()
        except Exception:
            pass

        self._studio_header_timer = QTimer(self)
        self._studio_header_timer.setInterval(1000)
        self._studio_header_timer.timeout.connect(self._update_studio_header)
        self._studio_header_timer.start()
        self._update_studio_header()

        self.tick = QTimer(self)
        self.tick.setInterval(250)
        self.tick.timeout.connect(self._on_tick)
        self.tick.start()

        # Timeline ao vivo: contador de tempo dos vídeos (fila + fundo)
        self._timeline_timer = QTimer(self)
        self._timeline_timer.setInterval(200)
        self._timeline_timer.timeout.connect(self._update_timeline_progress)
        self._timeline_timer.start()
        try:
            QTimer.singleShot(300, self._update_vidq_total_label)
        except Exception:
            pass

        # Backup automático da cena (a cada 30s) — protege contra fechamento repentino
        self._scene_restored_once = False
        self._force_quit = False
        self._scene_backup_timer = QTimer(self)
        self._scene_backup_timer.setInterval(30000)
        self._scene_backup_timer.timeout.connect(lambda: self._save_scene_backup(quiet=True))
        self._scene_backup_timer.start()

        # Espaço = pausar / continuar
        QShortcut(QKeySequence(Qt.Key_Space), self, self.toggle_play)
        QShortcut(QKeySequence(Qt.Key_R), self, self.reset)
        # Esc = emergência: fecha TODAS as projeções (inclui se mandou para "todos"
        # os monitores e cobriu o do moderador). Se não houver saída aberta, zera.
        QShortcut(QKeySequence(Qt.Key_Escape), self, self.emergency_escape)
        # F11 = alternar tela cheia da mesa
        QShortcut(QKeySequence(Qt.Key_F11), self, self.toggle_main_fullscreen)

        # Restaura as configurações do app (settings.json) por último, para
        # não serem sobrescritas pelos valores padrão acima.
        try:
            self._load_settings()
        except Exception:
            pass
        try:
            self._gpu_apply_mode()
        except Exception:
            pass

        # Controle remoto pelo iPhone (servidor na rede local; página v1.3.9).
        try:
            self._remote_start()
        except Exception:
            pass

    def _update_studio_header(self):
        """Atualiza o relógio da barra operacional sem alterar o relógio projetado."""
        try:
            if hasattr(self, "lbl_studio_clock"):
                self.lbl_studio_clock.setText(datetime.now().strftime("%H:%M:%S"))
            running = bool(getattr(self, "running", False))
            if hasattr(self, "btn_studio_start"):
                self.btn_studio_start.setEnabled(not running)
            if hasattr(self, "btn_studio_pause"):
                self.btn_studio_pause.setEnabled(running)
        except RuntimeError:
            pass

    # -- Controle remoto pelo iPhone (v1.3.0) -------------------------------
    def _remote_lan_ip(self):
        """IP do computador na rede local (para abrir o controle no iPhone)."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
            finally:
                s.close()
        except Exception:
            pass
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"

    def _remote_start(self):
        """Sobe o servidor do controle remoto (Wi-Fi/rede local)."""
        self._remote_cmd_queue = queue.Queue()
        self._remote_server = None
        self._remote_port = None
        self._remote_url = ""
        try:
            server = None
            for port in (8765, 8766, 8767, 8768, 8769):
                try:
                    server = ThreadingHTTPServer(("0.0.0.0", port), _RemoteHandler)
                    server.daemon_threads = True
                    server.app = self
                    break
                except OSError:
                    server = None
                    continue
            if server is None:
                return
            self._remote_server = server
            self._remote_port = port
            t = threading.Thread(
                target=server.serve_forever, kwargs={"poll_interval": 0.2}, daemon=True
            )
            t.start()
            ip = self._remote_lan_ip()
            self._remote_url = f"http://{ip}:{port}"
            try:
                self.statusBar().showMessage(
                    f"Controle remoto (celular): {self._remote_url}"
                )
            except Exception:
                pass
            self._remote_timer = QTimer(self)
            self._remote_timer.setInterval(100)
            self._remote_timer.timeout.connect(self._remote_drain_queue)
            self._remote_timer.start()
        except Exception as e:
            try:
                log_error("remote start", e)
            except Exception:
                pass

    def _remote_stop(self):
        try:
            t = getattr(self, "_remote_timer", None)
            if t is not None:
                t.stop()
        except Exception:
            pass
        try:
            server = getattr(self, "_remote_server", None)
            if server is not None:
                server.shutdown()
                server.server_close()
                self._remote_server = None
        except Exception:
            pass

    def _remote_drain_queue(self):
        """Aplica, na thread do Qt, os comandos que chegaram do iPhone."""
        q = getattr(self, "_remote_cmd_queue", None)
        if q is None:
            return
        while True:
            try:
                cmd = q.get_nowait()
            except queue.Empty:
                return
            try:
                self._remote_apply_cmd(cmd)
            except Exception as e:
                try:
                    log_error("remote cmd", e, text=str(cmd))
                except Exception:
                    pass

    def _remote_apply_cmd(self, cmd):
        if not isinstance(cmd, dict):
            return
        action = str(cmd.get("cmd") or "").strip().lower()
        if action == "toggle":
            self.toggle_play()
        elif action == "play":
            self.start()
        elif action == "pause":
            self.pause()
        elif action == "reset":
            self.reset()
        elif action == "blackout":
            self.toggle_blackout(not bool(getattr(self, "_blackout", False)))
        elif action == "preset":
            minutes = max(0, min(599, int(cmd.get("minutes", 0) or 0)))
            try:
                self.spin_min.setValue(minutes)
                self.spin_sec.setValue(0)
            except Exception:
                pass
            self.clear_expired_screen()
            self.apply_preset_time()
        elif action in ("add", "sub"):
            delta = int(cmd.get("seconds", 60) or 60)
            if action == "sub":
                delta = -delta
            self.total_seconds = max(
                0, float(getattr(self, "total_seconds", 0) or 0) + delta
            )
            if delta > 0 and getattr(self, "expired_active", False):
                self.clear_expired_screen()
            self.atualizar_texto_cronometro()
            self.refresh_outputs()
        elif action == "mode":
            down = str(cmd.get("value") or "").strip().lower() in (
                "down", "regressiva", "countdown", "true", "1",
            )
            try:
                self.chk_countdown.setChecked(down)
            except Exception:
                pass
            try:
                self._flags()
            except Exception:
                self.count_down = down
                self.refresh_outputs()
        elif action == "set":
            minutes = max(0, min(599, int(cmd.get("minutes", 0) or 0)))
            seconds = max(0, min(59, int(cmd.get("seconds", 0) or 0)))
            try:
                self.spin_min.setValue(minutes)
                self.spin_sec.setValue(seconds)
            except Exception:
                pass
            self.clear_expired_screen()
            self.apply_preset_time()
        elif action == "aviso":
            text = str(cmd.get("text") or "").strip()[:140]
            if text:
                try:
                    self.edit_aviso.setPlainText(text)
                except Exception:
                    self.aviso_text = text
                self._aviso_send_telao()
        elif action == "aviso_hide":
            self._aviso_hide()
        elif action == "color":
            self._remote_apply_color(cmd)
        elif action == "bg_mode":
            self._remote_apply_bg_mode(cmd)
        elif action == "font":
            self._remote_apply_font(cmd)
        elif action == "aviso_lang":
            self._remote_apply_aviso_lang(cmd)

    @staticmethod
    def _remote_hex(value):
        """Valida cor #RRGGBB vinda do celular; None se inválida."""
        v = str(value or "").strip()
        if len(v) != 7 or not v.startswith("#"):
            return None
        try:
            int(v[1:], 16)
        except ValueError:
            return None
        return "#" + v[1:].upper()

    def _remote_apply_color(self, cmd):
        """Cor de fundo/número/aviso pelo celular, nos controles reais."""
        hx = self._remote_hex(cmd.get("value"))
        target = str(cmd.get("target") or "").strip().lower()
        if hx is None or target not in ("bg", "bg_top", "bg_bottom", "number", "aviso"):
            return
        try:
            lum = (0.299 * int(hx[1:3], 16) + 0.587 * int(hx[3:5], 16)
                   + 0.114 * int(hx[5:7], 16))
        except ValueError:
            lum = 0
        fg = "#000" if lum > 140 else "#fff"
        if target in ("bg", "bg_top", "bg_bottom"):
            # Fundo do Monitor A/telão: 1 cor ou 2 faixas horizontais
            # (metade/metade), mesmo mecanismo do desktop
            # (bg_color_a/bg_color_a_bottom/bg_dual_a).
            if target == "bg_bottom":
                self.bg_color_a_bottom = hx
                # igual ao desktop: escolher a cor de baixo liga o dual
                self.bg_dual_a = True
            elif target == "bg_top" and getattr(self, "bg_dual_a", False):
                self.bg_color_a = hx
            else:
                # 1 cor: topo e baixo iguais, dual desligado
                self.bg_color_a = hx
                self.bg_color_a_bottom = hx
                self.bg_dual_a = False
            self._remote_sync_bg_widgets()
            modo = "2 cores" if getattr(self, "bg_dual_a", False) else "1 cor"
            self._set_pvw_status(
                f"Fundo A · {modo} · cima {self.bg_color_a} · "
                f"baixo {self.bg_color_a_bottom} (celular)")
        elif target == "number":
            self.color_crono = hx
            self._user_color_crono = hx
            try:
                self.btn_color_crono.setStyleSheet(
                    f"background:{hx}; color:#000; font-weight:700;")
            except Exception:
                pass
            self._set_pvw_status(f"Cor do número · {hx} (celular)")
        else:
            self.aviso_color = hx
            try:
                self.btn_aviso_color.setStyleSheet(
                    f"background:{hx}; color:#111; font-weight:800;")
            except Exception:
                pass
            self._set_pvw_status(f"Cor do aviso · {hx} (celular)")
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass

    def _remote_sync_bg_widgets(self):
        """Reflete fundo 1/2 cores nos botões/checkbox reais do desktop."""
        try:
            self.chk_bg_dual_a.blockSignals(True)
            self.chk_bg_dual_a.setChecked(bool(getattr(self, "bg_dual_a", False)))
            self.chk_bg_dual_a.blockSignals(False)
        except Exception:
            pass
        for btn, hx in ((getattr(self, "btn_bg_color_a", None),
                         getattr(self, "bg_color_a", "#000000")),
                        (getattr(self, "btn_bg_color_a2", None),
                         getattr(self, "bg_color_a_bottom", "#111111"))):
            try:
                if btn is not None:
                    lum = (0.299 * int(hx[1:3], 16) + 0.587 * int(hx[3:5], 16)
                           + 0.114 * int(hx[5:7], 16))
                    fg = "#000" if lum > 140 else "#fff"
                    btn.setStyleSheet(
                        f"background:{hx}; color:{fg}; font-weight:800; padding:4px 10px;")
            except Exception:
                pass

    def _remote_apply_bg_mode(self, cmd):
        """Fundo 1 cor ou 2 cores (metade/metade) pelo celular."""
        mode = str(cmd.get("value") or "").strip().lower()
        if mode not in ("single", "dual", "1", "2"):
            return
        if mode in ("dual", "2"):
            self.bg_dual_a = True
        else:
            self.bg_dual_a = False
            self.bg_color_a_bottom = self.bg_color_a
        self._remote_sync_bg_widgets()
        self._set_pvw_status(
            "Fundo A · 2 cores (metade/metade) (celular)"
            if self.bg_dual_a else "Fundo A · 1 cor (celular)")
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass

    def _remote_apply_font(self, cmd):
        """Fonte do número/aviso pelo celular, via spins reais (limites)."""
        target = str(cmd.get("target") or "").strip().lower()
        spin = None
        if target == "number":
            spin = getattr(self, "spin_font_crono", None)
        elif target == "aviso":
            spin = getattr(self, "spin_aviso_font", None)
        if spin is None:
            return
        try:
            if cmd.get("value") is not None:
                value = int(cmd.get("value"))
            else:
                value = int(spin.value()) + int(cmd.get("delta") or 0)
        except (TypeError, ValueError):
            return
        value = max(int(spin.minimum()), min(int(spin.maximum()), value))
        # setValue dispara _fonts/_aviso_live_font: clamp de posição,
        # refresh das saídas e PVW, igual mexer no programa.
        spin.setValue(value)

    def _remote_apply_aviso_lang(self, cmd):
        """Idioma da escrita do aviso pelo celular (mecanismo real)."""
        code = str(cmd.get("value") or "").strip().lower()
        if code not in LANG_PACKS:
            return
        combo = getattr(self, "combo_aviso_lang", None)
        idx = combo.findData(code) if combo is not None else -1
        if idx >= 0:
            if combo.currentIndex() == idx:
                self._apply_aviso_lang(code)
            else:
                # dispara _on_aviso_lang_changed: traduz pelo mecanismo
                # existente (offline na hora, online em segundo plano)
                combo.setCurrentIndex(idx)
        else:
            self._apply_aviso_lang(code)

    def _remote_state(self):
        expired = bool(getattr(self, "expired_active", False))
        if expired:
            ot = int(float(getattr(self, "overtime_seconds", 0.0) or 0.0))
            h, rem = divmod(ot, 3600)
            m, s = divmod(rem, 60)
            text = f"+{h:d}h {m:02d}:{s:02d}" if h else f"+{m:02d}:{s:02d}"
        else:
            try:
                text = self.crono_text()
            except Exception:
                text = "00:00"
        total = float(getattr(self, "total_seconds", 0) or 0)
        level = "ok"
        if getattr(self, "count_down", False) and not expired:
            if total <= 60:
                level = "danger"
            elif total <= 300:
                level = "warn"
        return {
            "version": APP_VERSION,
            "running": bool(getattr(self, "running", False)),
            "count_down": bool(getattr(self, "count_down", False)),
            "total_seconds": int(total),
            "text": text,
            "clock": datetime.now().strftime("%H:%M:%S"),
            "blackout": bool(getattr(self, "_blackout", False)),
            "expired": expired,
            "overtime_seconds": int(float(getattr(self, "overtime_seconds", 0.0) or 0.0)),
            "level": level,
            "aviso_active": bool(getattr(self, "aviso_active", False)),
            "aviso_text": str(getattr(self, "aviso_text", "") or ""),
            "bg_color": str(getattr(self, "bg_color_a", "#000000") or "#000000"),
            "bg_color_bottom": str(
                getattr(self, "bg_color_a_bottom", "#111111") or "#111111"),
            "bg_dual": bool(getattr(self, "bg_dual_a", False)),
            "number_color": str(
                getattr(self, "_user_color_crono", None)
                or getattr(self, "color_crono", "#00FFCC") or "#00FFCC"),
            "aviso_color": str(getattr(self, "aviso_color", "#FFEE88") or "#FFEE88"),
            "font_number": int(getattr(self, "font_crono", 0) or 0),
            "font_aviso": int(getattr(self, "aviso_font", 0) or 0),
            "aviso_lang": str(getattr(self, "aviso_lang", "pt") or "pt"),
            "aviso_lang_name": lang_pack(
                str(getattr(self, "aviso_lang", "pt") or "pt")).get("name", ""),
        }

    def _remote_show_dialog(self):
        """Janela com QR code + endereço para abrir o remoto no iPhone."""
        url = getattr(self, "_remote_url", "") or ""
        dlg = QDialog(self)
        dlg.setWindowTitle("Controle remoto no celular")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(12)
        title = QLabel("📱  Controle remoto no celular")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:19px; font-weight:800; color:#FF8C00;")
        lay.addWidget(title)
        if url:
            matrix = None
            try:
                matrix = _qr_matrix(url)
            except Exception:
                matrix = None
            if matrix:
                n = len(matrix)
                scale, quiet = 9, 4
                img = QImage((n + 2 * quiet) * scale, (n + 2 * quiet) * scale,
                             QImage.Format_RGB32)
                img.fill(QColor("#FFFFFF"))
                painter = QPainter(img)
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor("#000000"))
                for y, row in enumerate(matrix):
                    for x, dark in enumerate(row):
                        if dark:
                            painter.drawRect((x + quiet) * scale, (y + quiet) * scale,
                                             scale, scale)
                painter.end()
                qr_label = QLabel()
                qr_label.setAlignment(Qt.AlignCenter)
                qr_label.setPixmap(QPixmap.fromImage(img))
                lay.addWidget(qr_label)
            steps = QLabel(
                "Funciona em <b>qualquer celular</b> (iPhone ou Android)<br>"
                "e em <b>qualquer navegador</b> (Safari, Chrome,<br>"
                "Samsung Internet, Firefox…).<br><br>"
                "1. Celular e computador na <b>mesma rede Wi-Fi</b>.<br>"
                "2. Aponte a <b>câmera do celular</b> para o QR code<br>"
                "&nbsp;&nbsp;&nbsp;e toque no link que aparecer (ou digite<br>"
                "&nbsp;&nbsp;&nbsp;o endereço abaixo no navegador).<br>"
                "3. No menu do navegador: <b>Adicionar à Tela<br>"
                "&nbsp;&nbsp;&nbsp;de Início</b> para virar um app."
            )
            steps.setStyleSheet("font-size:15px;")
            lay.addWidget(steps)
            url_label = QLabel(url)
            url_label.setAlignment(Qt.AlignCenter)
            url_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            url_label.setStyleSheet(
                "font-size:19px; font-weight:800; color:#00FFCC; "
                "background:#101018; border:1px solid #2E2E3D; "
                "border-radius:10px; padding:10px;"
            )
            lay.addWidget(url_label)
            btn_copy = QPushButton("Copiar endereço")
            btn_copy.setMinimumHeight(40)

            def _copy():
                try:
                    QGuiApplication.clipboard().setText(url)
                    btn_copy.setText("✓ Endereço copiado")
                except Exception:
                    pass

            btn_copy.clicked.connect(_copy)
            lay.addWidget(btn_copy)
        else:
            lay.addWidget(QLabel(
                "O servidor do controle remoto não conseguiu subir "
                "(portas 8765–8769 ocupadas?). Feche o programa que "
                "usa essas portas e abra o A Media de novo."
            ))
        btn_close = QPushButton("Fechar")
        btn_close.setMinimumHeight(40)
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)
        dlg.exec()

    def crono_text(self):
        sec = max(0, int(self.total_seconds))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        if h > 0:
            return f"{h:d}h {m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def crono_text_cap(self):
        """Texto do cronômetro só do overlay na captura (valor independente)."""
        if getattr(self, "expired_cap_active", False):
            ot = int(float(getattr(self, "overtime_seconds_cap", 0.0) or 0.0))
            base = sys_str(getattr(self, "footer_cap_lang", None) or getattr(self, "ui_lang", "pt") or "pt", "expired")
            if ot > 0:
                h, rem = divmod(ot, 3600)
                m, s = divmod(rem, 60)
                if h > 0:
                    return f"{base}\n+{h:d}h {m:02d}:{s:02d}"
                return f"{base}\n+{m:02d}:{s:02d}"
            return base
        sec = max(0, int(getattr(self, "total_seconds_cap", 0)))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        if h > 0:
            return f"{h:d}h {m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def clock_text(self):
        return datetime.now().strftime("%H:%M:%S")

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main = QVBoxLayout(root)
        main.setContentsMargins(10, 8, 10, 8)
        main.setSpacing(8)

        # ===== BARRA DE OPERAÇÃO PROFISSIONAL =====
        self.studio_header = QFrame()
        self.studio_header.setObjectName("studioHeader")
        self.studio_header.setMinimumHeight(62)
        self.studio_header.setMaximumHeight(76)
        header = QHBoxLayout(self.studio_header)
        header.setContentsMargins(14, 8, 14, 8)
        header.setSpacing(10)
        brand = QVBoxLayout()
        brand.setSpacing(1)
        self.lbl_studio_brand = QLabel("A MEDIA PRESENTER")
        self.lbl_studio_brand.setObjectName("studioBrand")
        self.lbl_studio_subtitle = QLabel("CENTRAL DE OPERAÇÃO  •  CRONÔMETRO / CAPTURA / PROJEÇÃO")
        self.lbl_studio_subtitle.setObjectName("studioSubtitle")
        brand.addWidget(self.lbl_studio_brand)
        brand.addWidget(self.lbl_studio_subtitle)
        header.addLayout(brand, 1)
        self.lbl_studio_clock = QLabel("--:--:--")
        self.lbl_studio_clock.setObjectName("studioClock")
        self.lbl_studio_clock.setAlignment(Qt.AlignCenter)
        header.addWidget(self.lbl_studio_clock)
        self.btn_studio_start = QPushButton("▶  INICIAR")
        self.btn_studio_pause = QPushButton("Ⅱ  PAUSAR")
        self.btn_studio_reset = QPushButton("↺  ZERAR")
        self.btn_studio_blackout = QPushButton("●  BLACKOUT")
        # Botão universal de saídas: projeta tudo de uma vez
        # (cronômetro+relógio, dia da semana e captura).
        self.btn_studio_open_outputs = QPushButton("▶  ABRIR SAÍDAS")
        self.btn_studio_open_outputs.setToolTip(
            "Projeta todas as saídas de uma vez: cronômetro+relógio, "
            "dia da semana e captura, cada uma no monitor roteado"
        )
        self.btn_studio_close_outputs = QPushButton("■  FECHAR SAÍDAS")
        # v1.3.9: abre o QR code/endereço do controle remoto do iPhone.
        self.btn_studio_remote = QPushButton("📱  CELULAR")
        self.btn_studio_remote.setToolTip(
            "Controle remoto pelo celular (qualquer aparelho e navegador): "
            "mostra o QR code e o endereço para abrir na mesma rede Wi-Fi"
        )
        self.btn_studio_blackout.setCheckable(True)
        # v1.7.0: barra superior serve o MONITOR A (cronômetro);
        # ABRIR/FECHAR SAÍDAS valem para o programa inteiro.
        self.btn_studio_start.setToolTip("Iniciar o cronômetro (Monitor A)")
        self.btn_studio_pause.setToolTip("Pausar o cronômetro (Monitor A)")
        self.btn_studio_reset.setToolTip("Zerar o cronômetro (Monitor A)")
        self.btn_studio_blackout.setToolTip(
            "Blackout só do Monitor A (cronômetro/relógio) — "
            "B e C têm o blackout próprio deles")
        self.btn_studio_close_outputs.setToolTip(
            "Fecha TODAS as saídas do programa (A, B e C); "
            "o painel continua aberto e operável")
        for b in (self.btn_studio_start, self.btn_studio_pause, self.btn_studio_reset,
                  self.btn_studio_blackout, self.btn_studio_open_outputs,
                  self.btn_studio_close_outputs, self.btn_studio_remote):
            b.setMinimumHeight(36)
            b.setCursor(Qt.PointingHandCursor)
            header.addWidget(b)
        self.btn_studio_start.clicked.connect(self.start)
        self.btn_studio_pause.clicked.connect(self.pause)
        self.btn_studio_reset.clicked.connect(self.reset)
        self.btn_studio_open_outputs.clicked.connect(self.open_all_outputs)
        self.btn_studio_close_outputs.clicked.connect(self.close_all_outputs)
        self.btn_studio_remote.clicked.connect(self._remote_show_dialog)
        main.addWidget(self.studio_header)

        # Splitter horizontal: controles (scroll) | preview — responsivo em qualquer resolução
        self._splitter = QSplitter(Qt.Horizontal)
        self._splitter.setChildrenCollapsible(False)

        # ===== ESQUERDA: dígitos + controles (scroll) =====
        left_host = QWidget()
        left = QVBoxLayout(left_host)
        left.setContentsMargins(4, 4, 4, 4)
        left.setSpacing(4)

        # Logo no topo da coluna de controles
        logo_row = QHBoxLayout()
        logo_row.setContentsMargins(4, 4, 4, 2)
        logo_row.setAlignment(Qt.AlignCenter)
        self.lbl_logo = QLabel()
        self.lbl_logo.setAlignment(Qt.AlignCenter)
        self.lbl_logo.setMinimumHeight(104)
        self.lbl_logo.setMaximumHeight(134)
        self.lbl_logo.setMinimumWidth(260)
        self.lbl_logo.setStyleSheet(
            "background: #0A0A12; border: 1px solid #3A3060; border-radius: 8px; padding: 4px;"
        )
        logo_path = find_app_logo()
        loaded = False
        if logo_path is not None:
            try:
                pm = QPixmap(str(logo_path))
                if not pm.isNull():
                    self.lbl_logo.setPixmap(
                        pm.scaled(420, 118, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    )
                    loaded = True
                    try:
                        self.setWindowIcon(QIcon(str(logo_path)))
                    except Exception:
                        pass
            except Exception as e:
                print("[logo]", e)
        if not loaded:
            self.lbl_logo.setText("A Media Presenter")
            self.lbl_logo.setStyleSheet(
                "color:#FF8C00; font-weight:900; font-size:30px;"
                "background:#12081f; border:1px solid #7b2cbf; border-radius:8px; padding:8px;"
            )
        logo_row.addWidget(self.lbl_logo, 1)
        left.addLayout(logo_row)

        dig_row = QHBoxLayout()
        dig_row.setSpacing(3)
        dig_row.setContentsMargins(0, 2, 0, 2)
        dig_row.setAlignment(Qt.AlignCenter)
        self.dig_min_dez = DigitoCronometro(600, self)
        self.dig_min_uni = DigitoCronometro(60, self)
        # "h" ao lado da hora (visível só com 1h+)
        self.lbl_hour_h = QLabel("h")
        self.lbl_hour_h.setAlignment(Qt.AlignCenter)
        self.lbl_hour_h.setFixedSize(28, 120)
        self.lbl_hour_h.setStyleSheet(
            "color:#00FFCC; font: bold 18px 'Segoe UI'; background:transparent; border:none;"
        )
        self.lbl_hour_h.setToolTip("Horas")
        self.lbl_hour_h.hide()
        sep1 = QLabel(":")
        sep1.setAlignment(Qt.AlignCenter)
        sep1.setFixedSize(32, 120)
        sep1.setStyleSheet(
            "color:#00FFCC; font-family:Consolas,'Courier New'; font-size:77px; font-weight:900;"
        )
        self._sep_colon = sep1
        self.dig_seg_dez = DigitoCronometro(10, self)
        self.dig_seg_uni = DigitoCronometro(1, self)
        dig_row.addStretch(1)
        dig_row.addWidget(self.dig_min_dez)
        dig_row.addWidget(self.dig_min_uni)
        dig_row.addWidget(self.lbl_hour_h)
        dig_row.addWidget(sep1)
        dig_row.addWidget(self.dig_seg_dez)
        dig_row.addWidget(self.dig_seg_uni)
        dig_row.addStretch(1)
        left.addLayout(dig_row)

        # transport
        tr = QHBoxLayout()
        self.btn_play = QPushButton("▶  Iniciar")
        self.btn_pause = QPushButton("⏸  Pausar")
        self.btn_reset = QPushButton("↺  Zerar")
        for b in (self.btn_play, self.btn_pause, self.btn_reset):
            b.setMinimumHeight(30)
            tr.addWidget(b)
        left.addLayout(tr)

        # flags
        flags = QHBoxLayout()
        self.chk_crono = QCheckBox("Cronômetro")
        self.chk_crono.setChecked(True)
        self.chk_clock = QCheckBox("Relógio")
        self.chk_clock.setChecked(True)
        self.chk_countdown = QCheckBox("Regressiva")
        self.chk_expired = QCheckBox("Aviso ao zerar")
        self.chk_expired.setChecked(True)
        self.chk_expired.setToolTip("Regressiva: TEMPO ESGOTADO ao zerar")
        flags.addWidget(self.chk_crono)
        flags.addWidget(self.chk_clock)
        flags.addWidget(self.chk_countdown)
        left.addLayout(flags)
        left.addWidget(self.chk_expired)

        # preset tempo
        preset = QHBoxLayout()
        preset.addWidget(QLabel("Preset"))
        self.spin_min = QSpinBox()
        self.spin_min.setRange(0, 5999)
        self.spin_min.setSuffix(" min")
        self.spin_min.setToolTip("Minutos totais (60+ = 1h ou mais; aparece o indicador h)")
        self.spin_sec = QSpinBox()
        self.spin_sec.setRange(0, 59)
        self.spin_sec.setSuffix(" s")
        self.btn_apply_time = QPushButton("Aplicar")
        preset.addWidget(self.spin_min)
        preset.addWidget(self.spin_sec)
        preset.addWidget(self.btn_apply_time)
        left.addLayout(preset)

        # fontes e cores
        box = QFrame()
        box.setStyleSheet("QFrame{border:1px solid #2A3A4A; border-radius:8px;}")
        bg = QGridLayout(box)
        # v1.3.1 (responsivo): margens menores — com as margens padrão do
        # grid (11 px) a caixa tinha ~326 px e estourava o painel de
        # controles em janelas de 50% (~325 px de viewport).
        bg.setContentsMargins(6, 6, 6, 6)
        bg.setSpacing(4)
        _spin_side = (
            "QSpinBox{"
            "  min-height:28px; max-width:92px; padding:2px 20px 2px 6px;"
            "  background:#121820; color:#E8F0F8;"
            "  border:1px solid #3A4A5A; border-radius:5px;"
            "}"
            "QSpinBox::up-button, QSpinBox::down-button{"
            "  width:18px; border-left:1px solid #3A4A5A; background:#1A2430;"
            "}"
            "QSpinBox::up-button:hover, QSpinBox::down-button:hover{"
            "  background:#2A3A4A;"
            "}"
            "QSpinBox::up-arrow{ width:8px; height:8px; }"
            "QSpinBox::down-arrow{ width:8px; height:8px; }"
        )
        bg.addWidget(QLabel("Fonte cronômetro"), 0, 0)
        self.spin_font_crono = QSpinBox()
        self.spin_font_crono.setRange(24, 900)
        self.spin_font_crono.setValue(self.font_crono)
        self.spin_font_crono.setFixedWidth(88)
        self.spin_font_crono.setSuffix(" px")
        self.spin_font_crono.setButtonSymbols(QSpinBox.UpDownArrows)
        self.spin_font_crono.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.spin_font_crono.setStyleSheet(_spin_side)
        bg.addWidget(self.spin_font_crono, 0, 1)
        self.btn_color_crono = QPushButton("Cor")
        self.btn_color_crono.setMaximumWidth(48)
        self.btn_color_crono.setStyleSheet(f"background:{self.color_crono}; color:#000; font-weight:700;")
        bg.addWidget(self.btn_color_crono, 0, 2)
        self.btn_pick_crono = QPushButton("…")
        self.btn_pick_crono.setFixedWidth(32)
        bg.addWidget(self.btn_pick_crono, 0, 3)

        bg.addWidget(QLabel("Fonte relógio"), 1, 0)
        self.spin_font_clock = QSpinBox()
        self.spin_font_clock.setRange(16, 900)
        self.spin_font_clock.setValue(self.font_clock)
        self.spin_font_clock.setFixedWidth(88)
        self.spin_font_clock.setSuffix(" px")
        self.spin_font_clock.setButtonSymbols(QSpinBox.UpDownArrows)
        self.spin_font_clock.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.spin_font_clock.setStyleSheet(_spin_side)
        bg.addWidget(self.spin_font_clock, 1, 1)
        self.btn_color_clock = QPushButton("Cor")
        self.btn_color_clock.setMaximumWidth(48)
        self.btn_color_clock.setStyleSheet(f"background:{self.color_clock}; color:#000; font-weight:700;")
        bg.addWidget(self.btn_color_clock, 1, 2)
        self.btn_pick_clock = QPushButton("…")
        self.btn_pick_clock.setFixedWidth(32)
        bg.addWidget(self.btn_pick_clock, 1, 3)
        # Fundo do Painel A (MONITOR A) — 1 cor ou 2 faixas horizontais
        bg.addWidget(QLabel("Fundo A · topo"), 2, 0)
        self.btn_bg_color_a = QPushButton("Topo")
        self.btn_bg_color_a.setToolTip("Cor da faixa SUPERIOR (cronômetro / relógio)")
        self.btn_bg_color_a.setStyleSheet(
            f"background:{self.bg_color_a}; color:#fff; font-weight:800; padding:4px 10px;"
        )
        bg.addWidget(self.btn_bg_color_a, 2, 1)
        self.btn_bg_pick_a = QPushButton("…")
        self.btn_bg_pick_a.setFixedWidth(32)
        self.btn_bg_pick_a.setToolTip("Escolher cor do topo do Painel A")
        bg.addWidget(self.btn_bg_pick_a, 2, 2)
        self.chk_bg_dual_a = QCheckBox("2 cores")
        self.chk_bg_dual_a.setToolTip(
            "Duas cores horizontais no MONITOR A:\n"
            "topo = cronômetro · baixo = frase/aviso"
        )
        self.chk_bg_dual_a.setStyleSheet("color:#9AD0FF; font-weight:700;")
        bg.addWidget(self.chk_bg_dual_a, 2, 3)
        bg.addWidget(QLabel("Fundo A · baixo"), 3, 0)
        self.btn_bg_color_a2 = QPushButton("Baixo")
        self.btn_bg_color_a2.setToolTip("Cor da faixa INFERIOR (frase / aviso)")
        self.btn_bg_color_a2.setStyleSheet(
            f"background:{self.bg_color_a_bottom}; color:#fff; font-weight:800; padding:4px 10px;"
        )
        bg.addWidget(self.btn_bg_color_a2, 3, 1)
        self.btn_bg_pick_a2 = QPushButton("…")
        self.btn_bg_pick_a2.setFixedWidth(32)
        self.btn_bg_pick_a2.setToolTip("Escolher cor da faixa de baixo do Painel A")
        bg.addWidget(self.btn_bg_pick_a2, 3, 2)
        self.spin_bg_split_a = QSpinBox()
        self.spin_bg_split_a.setRange(30, 90)
        self.spin_bg_split_a.setValue(int(round(self.bg_split_a * 100)))
        self.spin_bg_split_a.setSuffix(" %")
        self.spin_bg_split_a.setToolTip("Altura da faixa de cima (cronômetro). O resto é a faixa de baixo.")
        self.spin_bg_split_a.setFixedWidth(78)
        self.spin_bg_split_a.setMinimumHeight(28)
        self.spin_bg_split_a.setButtonSymbols(QSpinBox.UpDownArrows)
        self.spin_bg_split_a.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.spin_bg_split_a.setStyleSheet(
            "QSpinBox{"
            "  min-height:28px; max-width:78px; padding:2px 18px 2px 4px;"
            "  background:#121820; color:#E8F0F8;"
            "  border:1px solid #3A4A5A; border-radius:5px;"
            "}"
            "QSpinBox::up-button, QSpinBox::down-button{"
            "  width:16px; border-left:1px solid #3A4A5A; background:#1A2430;"
            "}"
            "QSpinBox::up-button:hover, QSpinBox::down-button:hover{"
            "  background:#2A3A4A;"
            "}"
            "QSpinBox::up-arrow{ width:8px; height:8px; }"
            "QSpinBox::down-arrow{ width:8px; height:8px; }"
        )
        bg.addWidget(self.spin_bg_split_a, 3, 3)
        left.addWidget(box)

        # Centralizar PVW vai para o rodapé dos controles (último)

        # idioma (calendário + dia da semana) — linha compacta, sem scroll extra
        lang_row = QHBoxLayout()
        lang_row.setContentsMargins(0, 0, 0, 0)
        lang_row.setSpacing(6)
        lang_row.addWidget(QLabel("Idioma"))
        self.combo_lang = QComboBox()
        for code, pack in LANG_PACKS.items():
            self.combo_lang.addItem(pack["name"], code)
        self.combo_lang.setCurrentIndex(0)
        self.combo_lang.setMaximumHeight(28)
        self.combo_lang.setToolTip("Idioma do dia da semana e da data (não altera Aviso nem texto da captura)")
        lang_row.addWidget(self.combo_lang, 1)
        self.btn_about = QPushButton("Sobre")
        self.btn_about.setMaximumHeight(28)
        self.btn_about.setMinimumWidth(56)
        self.btn_about.setToolTip("Sobre o autor / desenvolvedor")
        self.btn_about.setStyleSheet(
            "QPushButton{background:#1A1528; color:#C8A0FF; font-weight:800; font-size:11px;"
            " border:1px solid #4A3A68; border-radius:6px; padding:2px 8px;}"
            "QPushButton:hover{background:#2A2040; color:#E0C8FF;}"
        )
        lang_row.addWidget(self.btn_about)
        left.addLayout(lang_row)

        # --- roteamento ---
        # v1.5.0: a barrinha roxa de ROTEAMENTO sobe ao topo da coluna
        # de controles (logo abaixo do logo), como o Alan pediu — antes
        # ela ficava ~600 px abaixo, depois de dígitos/fontes/idioma.
        # A seção inteira (faixa + linhas) vai num contêiner inserido
        # no topo; os controles são os mesmos, só mudam de lugar.
        self._routing_header = self._h(
            "ROTEAMENTO — monitores externos", highlight=True, tone="purple")
        _route_host = QWidget()
        route_box = QVBoxLayout(_route_host)
        route_box.setContentsMargins(0, 0, 0, 0)
        route_box.setSpacing(4)
        route_box.addWidget(self._routing_header)

        self.combo_crono_mon = QComboBox()
        self.combo_clock_mon = QComboBox()
        self.combo_both_mon = QComboBox()
        self._refill_monitors()

        # v1.7.0: trio Telão/Desligar tela/Blackout alinhado em
        # coluna à DIREITA em cada linha/monitor, mesmo tamanho.
        # O blackout é do MONITOR A (os 3 botões, um por linha de
        # roteamento, são o mesmo blackout sincronizado).
        self.btn_blackout_crono = self._make_blackout_btn(
            "Blackout do Monitor A (cronômetro/relógio)")
        self.btn_blackout_clock = self._make_blackout_btn(
            "Blackout do Monitor A (cronômetro/relógio)")
        self.btn_blackout = self._make_blackout_btn(
            "Blackout do Monitor A (cronômetro/relógio)")
        row_c = QHBoxLayout()
        row_c.addWidget(QLabel("Só cronômetro →"))
        row_c.addWidget(self.combo_crono_mon, 1)
        self.btn_proj_crono = QPushButton("→ Telão")
        self.btn_off_crono = self._make_screen_off_btn(
            "crono", "tela só do cronômetro")
        row_c.addLayout(self._telao_btn_column(
            self.btn_proj_crono, self.btn_off_crono,
            self.btn_blackout_crono))
        route_box.addLayout(row_c)

        row_k = QHBoxLayout()
        row_k.addWidget(QLabel("Só relógio →"))
        row_k.addWidget(self.combo_clock_mon, 1)
        self.btn_proj_clock = QPushButton("→ Telão")
        self.btn_off_clock = self._make_screen_off_btn(
            "clock", "tela só do relógio")
        row_k.addLayout(self._telao_btn_column(
            self.btn_proj_clock, self.btn_off_clock,
            self.btn_blackout_clock))
        route_box.addLayout(row_k)

        row_b = QHBoxLayout()
        row_b.addWidget(QLabel("Juntos →"))
        row_b.addWidget(self.combo_both_mon, 1)
        self.combo_output_fill = QComboBox()
        self.combo_output_fill.setMinimumWidth(96)
        self.combo_output_fill.setToolTip("Enquadramento 1080p no telão (cronômetro/relógio)")
        self.combo_output_fill.addItem("Fit 1080p", "fit")
        self.combo_output_fill.addItem("Preencher", "fill")
        self.combo_output_fill.addItem("Esticar", "stretch")
        row_b.addWidget(self.combo_output_fill)
        self.btn_proj_both = QPushButton("→ Telão")
        self.btn_off_both = self._make_screen_off_btn(
            "both", "tela do cronômetro + relógio juntos")
        row_b.addLayout(self._telao_btn_column(
            self.btn_proj_both, self.btn_off_both, self.btn_blackout))
        route_box.addLayout(row_b)

        act = QHBoxLayout()
        self.btn_refresh_mon = QPushButton("Atualizar monitores")
        self.btn_close = QPushButton("Fechar saídas")
        self.btn_close.setToolTip(
            "Fecha TODAS as saídas do programa (A, B e C)")
        self.btn_center = QPushButton("Centralizar PVW")
        self.btn_center.setToolTip("Centraliza textos no PVW (cronômetro / aviso / relógio)")
        act.addWidget(self.btn_refresh_mon, 1)
        act.addWidget(self.btn_center, 1)
        route_box.addLayout(act)
        act2 = QHBoxLayout()
        act2.addWidget(self.btn_close, 1)
        route_box.addLayout(act2)
        left.insertWidget(1, _route_host)  # topo dos controles, após o logo
        # Setup estilo vMix — salva/carrega cena completa com mídias
        setup_row = QHBoxLayout()
        self.btn_save_setup = QPushButton("💾 Salvar setup…")
        self.btn_save_setup.setToolTip(
            "Salva o estado atual (textos, posições, cores, filas e caminhos das mídias)\n"
            "como um arquivo .json — igual preset do vMix"
        )
        self.btn_save_setup.setStyleSheet(
            "QPushButton{background:#1A3A5A; color:#C8E0FF; font-weight:800;"
            " border:1px solid #3A6080; border-radius:6px; padding:4px 8px;}"
            "QPushButton:hover{background:#2A4A6A;}"
        )
        self.btn_load_setup = QPushButton("📂 Abrir setup…")
        self.btn_load_setup.setToolTip("Abre um setup salvo e restaura mídias + layout")
        self.btn_load_setup.setStyleSheet(
            "QPushButton{background:#1A4A3A; color:#C8F0D8; font-weight:800;"
            " border:1px solid #3A7060; border-radius:6px; padding:4px 8px;}"
            "QPushButton:hover{background:#2A5A4A;}"
        )
        setup_row.addWidget(self.btn_save_setup, 1)
        setup_row.addWidget(self.btn_load_setup, 1)
        left.addLayout(setup_row)

        exp = QHBoxLayout()
        self.btn_show_expired = QPushButton("Tempo esgotado")
        self.btn_show_expired.setToolTip("Força tela vermelha TEMPO ESGOTADO")
        self.btn_aviso = QPushButton("✉ Aviso")
        self.btn_aviso.setCheckable(True)
        self.btn_aviso.setStyleSheet(
            "QPushButton{background:#5A3A10; color:#FFE8A0; font-weight:800; border:1px solid #C09040;}"
            "QPushButton:checked{background:#A07020; color:#FFF;}"
        )
        self.btn_aviso.setToolTip("Clique: escreve texto, tamanho e cor para o telão do cronômetro")
        self.btn_clear_expired = QPushButton("Tirar aviso")
        self.btn_clear_expired.setToolTip("Remove TEMPO ESGOTADO e o aviso personalizado")
        exp.addWidget(self.btn_show_expired)
        exp.addWidget(self.btn_aviso)
        exp.addWidget(self.btn_clear_expired)
        left.addLayout(exp)

        # Painel Aviso ao vivo (parágrafos, presets, telão)
        av = QFrame()
        av.setStyleSheet("QFrame{border:1px solid #5A3A10; border-radius:8px; background:#1A1408;}")
        avl = QVBoxLayout(av)
        avl.setContentsMargins(6, 6, 6, 6)
        avl.setSpacing(4)
        # v1.3.1 (responsivo): duas linhas — numa só linha a fileira tinha
        # ~425 px e cortava os controles em janelas estreitas.
        av_top = QHBoxLayout()
        lbl_aviso_title = QLabel("Aviso / texto no telão (ao vivo · parágrafos)")
        lbl_aviso_title.setWordWrap(True)
        av_top.addWidget(lbl_aviso_title, 1)
        avl.addLayout(av_top)
        av_top2 = QHBoxLayout()
        av_top2.addWidget(QLabel("Idioma do aviso"))
        self.combo_aviso_lang = QComboBox()
        for code, pack in LANG_PACKS.items():
            self.combo_aviso_lang.addItem(pack["name"], code)
        self.combo_aviso_lang.setCurrentIndex(0)
        self.combo_aviso_lang.setToolTip(
            "Idioma das frases do Aviso — independente do idioma do dia da semana"
        )
        av_top2.addWidget(self.combo_aviso_lang, 1)
        avl.addLayout(av_top2)
        self.edit_aviso = QTextEdit()
        self.edit_aviso.setPlaceholderText("Escreva aqui… PVW ao vivo (telão opcional).\nEnter = nova linha / parágrafo.")
        self.edit_aviso.setMinimumHeight(72)
        self.edit_aviso.setMaximumHeight(120)
        self.edit_aviso.setPlainText(self.aviso_text)
        self.edit_aviso.setToolTip("Pode escrever e trocar idioma mesmo com o telão desligado — o PVW mostra o resultado")
        avl.addWidget(self.edit_aviso)
        avrow = QHBoxLayout()
        avrow.addWidget(QLabel("Tam."))
        self.spin_aviso_font = QSpinBox()
        self.spin_aviso_font.setRange(24, 900)
        self.spin_aviso_font.setValue(self.aviso_font)
        self.spin_aviso_font.setSuffix(" px")
        self.spin_aviso_font.setMinimumWidth(88)
        avrow.addWidget(self.spin_aviso_font)
        self.btn_aviso_color = QPushButton("Cor")
        self.btn_aviso_color.setStyleSheet(f"background:{self.aviso_color}; color:#111; font-weight:800;")
        avrow.addWidget(self.btn_aviso_color)
        # texto do aviso sempre ao vivo no PVW (sem checkbox)
        self.btn_aviso_telao = QPushButton("→ Telão")
        self.btn_aviso_telao.setToolTip("Mostra o texto do aviso no telão")
        avrow.addWidget(self.btn_aviso_telao)
        self.btn_aviso_hide = QPushButton("Ocultar")
        avrow.addWidget(self.btn_aviso_hide)
        avl.addLayout(avrow)
        avrow2 = QHBoxLayout()
        self.combo_aviso_preset = QComboBox()
        self.combo_aviso_preset.setMinimumWidth(120)
        avrow2.addWidget(self.combo_aviso_preset, 1)
        self.btn_aviso_save = QPushButton("Salvar frase")
        self.btn_aviso_load = QPushButton("Usar")
        self.btn_aviso_del = QPushButton("Apagar")
        avrow2.addWidget(self.btn_aviso_save)
        avrow2.addWidget(self.btn_aviso_load)
        avrow2.addWidget(self.btn_aviso_del)
        avl.addLayout(avrow2)
        left.addWidget(av)


        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setWidget(left_host)
        # v1.4.0: referências p/ clique no PVW rolar os controles.
        self._controls_scroll = scroll
        self._controls_host = left_host
        scroll.setMinimumWidth(280)
        scroll.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        # polimento final dos controles (evita corte de % / px)
        try:
            self._polish_spinboxes(left_host)
        except Exception:
            pass

        # ===== DIREITA: só as 3 janelas PVW (splitter vertical redimensionável) =====
        self.preview = PreviewCanvas(self)
        self.preview.setMinimumSize(120, 80)
        self.preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.preview_capture = CapturePreview(self)
        self.preview_capture.setMinimumSize(120, 80)
        self.preview_capture.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.preview_capture.setObjectName("previewCapture")
        self.preview_capture.setStyleSheet(
            "QWidget#previewCapture{background:#0A1018; border:1px solid #3A5068; border-radius:6px;}"
        )

        self.preview_compose = ComposePreviewCanvas(self)
        self.preview_compose.setMinimumSize(120, 80)
        self.preview_compose.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        def _make_pvw_pane(title, widget, tone="purple", key=None):
            pane = QWidget()
            lay = QVBoxLayout(pane)
            lay.setContentsMargins(2, 2, 2, 2)
            lay.setSpacing(3)
            header = self._h(title, highlight=True, tone=tone)
            lay.addWidget(header)
            lay.addWidget(widget, 1)
            if key:
                # v1.4.0: clique no monitor/cabeçalho navega p/ os controles.
                if not hasattr(self, "_pvw_panes"):
                    self._pvw_panes = {}
                self._pvw_panes[key] = (pane, header, widget)
            return pane

        # Layout de monitoramento tipo mesa de produção: dois monitores lado a lado
        # e uma faixa inferior para composição de dia/data/hora. Os divisores podem ser arrastados.
        self._pvw_top_split = QSplitter(Qt.Horizontal)
        self._pvw_top_split.setChildrenCollapsible(False)
        self._pvw_top_split.setHandleWidth(8)
        self._pvw_top_split.addWidget(
            _make_pvw_pane("MONITOR A · CRONÔMETRO / RELÓGIO / AVISO", self.preview, "purple", key="a")
        )
        self._pvw_top_split.addWidget(
            _make_pvw_pane("MONITOR B · CÂMERA / IMAGEM / FUNDO", self.preview_capture, "orange", key="b")
        )
        self._pvw_top_split.setStretchFactor(0, 1)
        self._pvw_top_split.setStretchFactor(1, 1)
        self._pvw_top_split.setSizes([500, 500])

        self._pvw_split = QSplitter(Qt.Vertical)
        self._pvw_split.setObjectName("studioPreviewSplit")
        self._pvw_split.setChildrenCollapsible(False)
        self._pvw_split.setHandleWidth(9)
        self._pvw_split.addWidget(self._pvw_top_split)
        self._pvw_split.addWidget(
            _make_pvw_pane("MONITOR C · DIA / DATA / HORA", self.preview_compose, "green", key="c")
        )
        self._pvw_split.setStretchFactor(0, 3)
        self._pvw_split.setStretchFactor(1, 2)
        # ~60% A+B / ~40% C — como na imagem de referência
        self._pvw_split.setSizes([560, 360])

        pvw_host = QWidget()
        pvw_lay = QVBoxLayout(pvw_host)
        pvw_lay.setContentsMargins(4, 4, 4, 4)
        pvw_lay.setSpacing(4)
        pvw_lay.addWidget(self._pvw_split, 1)
        self.lbl_pvw_status = QLabel("PVW · nada no telão")
        self.lbl_pvw_status.setAlignment(Qt.AlignCenter)
        self.lbl_pvw_status.setStyleSheet(
            "color:#7AB8FF; font-weight:700; font-size:11px; padding:2px;"
            "background:#0A1520; border-radius:4px;"
        )
        pvw_lay.addWidget(self.lbl_pvw_status)

        # ===== CAPTURAS (alinhado ao PVW de captura) =====
        self._section_b_header = self._h(
            "CAPTURAS · câmera / mídia / texto", highlight=True, tone="orange")
        left.addWidget(self._section_b_header)
        right = left  # controles da captura na coluna esquerda

        # ===== v1.6.1: MOSAICO 2 VÍDEOS + FOTO/FUNDO/TEXTO =====
        # Controles próprios, logo no início da seção da captura (clique
        # no Monitor B rola até aqui). Desligado, nada muda no Monitor B.
        self._mosaic_header = self._h(
            "MOSAICO · Vídeo 1 | Vídeo 2 | Foto/Fundo/Texto", highlight=False, tone="blue")
        left.addWidget(self._mosaic_header)
        mos_top = QHBoxLayout()
        self.chk_mosaic = QCheckBox("Ligar mosaico no Monitor B")
        self.chk_mosaic.setToolTip(
            "3 espaços verticais lado a lado no Monitor B: Vídeo 1,\n"
            "Vídeo 2 e foto/fundo com texto dinâmico, no PVW e no\n"
            "telão da captura, com os overlays por cima.\n"
            "Desligado: câmera/fundo/vídeo-sobre funcionam como antes.")
        self.chk_mosaic.setStyleSheet("color:#9AD0FF; font-weight:800;")
        mos_top.addWidget(self.chk_mosaic, 1)
        self.btn_mosaic_play_all = QPushButton("▶ Todos")
        self.btn_mosaic_play_all.setToolTip("Play nos 2 vídeos do mosaico")
        self.btn_mosaic_pause_all = QPushButton("⏸ Todos")
        self.btn_mosaic_pause_all.setToolTip("Pause nos 2 vídeos do mosaico")
        for b in (self.btn_mosaic_play_all, self.btn_mosaic_pause_all):
            b.setMinimumWidth(0)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            mos_top.addWidget(b, 1)
        left.addLayout(mos_top)
        self._mosaic_lbls = []
        self._mosaic_btns_play = []
        self._mosaic_btns_mute = []
        self._mosaic_sliders_vol = []
        self._mosaic_lbls_vol = []
        # v1.7.0: fila/posição/ligar-desligar por vertical
        self._mosaic_combos_mode = []
        self._mosaic_chks_visible = []   # 3 verticais (0,1,2)
        self._mosaic_lbls_pos = []
        for _i in range(MOSAIC_LANES):
            _row = QHBoxLayout()
            _row.setSpacing(4)
            _lbl = QLabel(f"{_i + 1}: (nenhum vídeo)")
            _lbl.setMinimumWidth(0)
            _lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            _lbl.setStyleSheet("color:#B0C8D8; font-size:11px; font-weight:700;")
            _btn_pick = QPushButton("Escolher…")
            _btn_pick.setToolTip(f"Escolher/trocar o vídeo {_i + 1} do mosaico")
            _btn_play = QPushButton("▶")
            _btn_play.setFixedWidth(36)
            _btn_play.setToolTip(f"Play/pause só do vídeo {_i + 1}")
            _btn_clear = QPushButton("✕")
            _btn_clear.setFixedWidth(32)
            _btn_clear.setToolTip(f"Remover o vídeo {_i + 1} do mosaico")
            _row.addWidget(_lbl, 1)
            _row.addWidget(_btn_pick)
            _row.addWidget(_btn_play)
            _row.addWidget(_btn_clear)
            left.addLayout(_row)
            self._mosaic_lbls.append(_lbl)
            self._mosaic_btns_play.append(_btn_play)
            _btn_pick.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_pick(idx))
            _btn_play.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_toggle(idx))
            _btn_clear.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_clear(idx))
            # v1.6.4: som INDEPENDENTE de cada vídeo, debaixo dele —
            # nasce MUTADO; subir um não desmuta o outro.
            _vol_row = QHBoxLayout()
            _vol_row.setSpacing(4)
            _lbl_som = QLabel(f"Som {_i + 1}")
            _lbl_som.setStyleSheet(
                "color:#B0C8D8; font-size:11px; font-weight:700;")
            _btn_mute = QPushButton("🔇")
            _btn_mute.setCheckable(True)
            _btn_mute.setFixedSize(36, 28)
            _btn_mute.setChecked(True)
            _btn_mute.setToolTip(
                f"Som do vídeo {_i + 1} começa MUTADO — clique para "
                "ouvir só este vídeo (ou suba o volume dele)")
            _slider_vol = QSlider(Qt.Horizontal)
            _slider_vol.setRange(0, 100)
            _slider_vol.setValue(80)
            _slider_vol.setMinimumWidth(60)
            _slider_vol.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)
            _slider_vol.setToolTip(
                f"Volume só do vídeo {_i + 1} "
                "(começa mutado; suba para ouvir este vídeo)")
            _lbl_vol = QLabel("mudo")
            _lbl_vol.setFixedWidth(36)
            _vol_row.addWidget(_lbl_som)
            _vol_row.addWidget(_btn_mute)
            _vol_row.addWidget(_slider_vol, 1)
            _vol_row.addWidget(_lbl_vol)
            left.addLayout(_vol_row)
            self._mosaic_btns_mute.append(_btn_mute)
            self._mosaic_sliders_vol.append(_slider_vol)
            self._mosaic_lbls_vol.append(_lbl_vol)
            _slider_vol.valueChanged.connect(
                lambda v, idx=_i: self._mosaic_volume_changed(idx, v))
            _btn_mute.toggled.connect(
                lambda on, idx=_i: self._mosaic_mute_changed(idx, on))
            # v1.7.0: FILA individual deste insert — um só em loop
            # ou vários em sequência (+loop da fila ou uma vez)
            _q_row = QHBoxLayout()
            _q_row.setSpacing(4)
            _btn_q_add = QPushButton("＋ Vários vídeos")
            _btn_q_add.setToolTip(
                f"Escolher 2 ou mais vídeos para a vertical {_i + 1}: "
                "eles tocam um depois do outro, em sequência, e "
                "repetem em loop (só nesta vertical)")
            _combo_mode = QComboBox()
            _combo_mode.setToolTip(
                f"Como os vídeos da vertical {_i + 1} tocam: somente "
                "um vídeo repetindo, ou vários em sequência com loop")
            _combo_mode.addItem("Somente um vídeo em loop", "one")
            _combo_mode.addItem(
                "Vários vídeos em loop na sequência", "queue_loop")
            _combo_mode.addItem(
                "Vários vídeos uma vez (sem loop)", "queue_once")
            _combo_mode.setMinimumWidth(0)
            _combo_mode.setSizePolicy(
                QSizePolicy.Expanding, QSizePolicy.Fixed)
            _btn_q_prev = QPushButton("⏮")
            _btn_q_prev.setFixedWidth(36)
            _btn_q_prev.setToolTip(f"Vídeo anterior da fila {_i + 1}")
            _btn_q_next = QPushButton("⏭")
            _btn_q_next.setFixedWidth(36)
            _btn_q_next.setToolTip(f"Próximo vídeo da fila {_i + 1}")
            _btn_q_clear = QPushButton("✕ sequência")
            _btn_q_clear.setToolTip(
                f"Voltar a somente um vídeo em loop na vertical "
                f"{_i + 1} (mantém o vídeo atual)")
            _q_row.addWidget(_btn_q_add)
            _q_row.addWidget(_combo_mode, 1)
            _q_row.addWidget(_btn_q_prev)
            _q_row.addWidget(_btn_q_next)
            _q_row.addWidget(_btn_q_clear)
            left.addLayout(_q_row)
            self._mosaic_combos_mode.append(_combo_mode)
            _btn_q_add.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_queue_add(idx))
            _combo_mode.currentIndexChanged.connect(
                lambda _x, idx=_i: self._mosaic_queue_mode_changed(idx))
            _btn_q_prev.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_queue_step(idx, -1))
            _btn_q_next.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_queue_step(idx, 1))
            _btn_q_clear.clicked.connect(
                lambda _=False, idx=_i: self._mosaic_queue_clear(idx))
            left.addLayout(self._mosaic_space_setup_row(_i))
        # --- v1.6.1: 3º espaço — foto/fundo + texto dinâmico ---
        _panel_row = QHBoxLayout()
        _panel_row.setSpacing(4)
        self._mosaic_panel_lbl = QLabel("3: (foto/fundo/texto)")
        self._mosaic_panel_lbl.setMinimumWidth(0)
        self._mosaic_panel_lbl.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._mosaic_panel_lbl.setStyleSheet(
            "color:#B0C8D8; font-size:11px; font-weight:700;")
        self.btn_mosaic_panel_pick = QPushButton("Foto…")
        self.btn_mosaic_panel_pick.setToolTip(
            "Escolher/trocar a foto do 3º espaço do mosaico")
        self.btn_mosaic_panel_clear = QPushButton("✕")
        self.btn_mosaic_panel_clear.setFixedWidth(32)
        self.btn_mosaic_panel_clear.setToolTip(
            "Remover a foto (volta ao fundo com texto)")
        _panel_row.addWidget(self._mosaic_panel_lbl, 1)
        _panel_row.addWidget(self.btn_mosaic_panel_pick)
        _panel_row.addWidget(self.btn_mosaic_panel_clear)
        left.addLayout(_panel_row)
        _panel_opt = QHBoxLayout()
        _panel_opt.setSpacing(4)
        self.btn_mosaic_panel_bg = QPushButton("Fundo")
        self.btn_mosaic_panel_bg.setToolTip(
            "Cor de fundo do 3º espaço (atrás da foto ajustada/texto)")
        self.combo_mosaic_panel_fit = QComboBox()
        self.combo_mosaic_panel_fit.setToolTip(
            "Encaixe da foto no 3º espaço:\n"
            "Preencher = corta sem distorcer\n"
            "Ajustar inteiro = foto completa sobre o fundo")
        self.combo_mosaic_panel_fit.addItem("Foto preencher", "crop")
        self.combo_mosaic_panel_fit.addItem("Foto inteira", "fit")
        self.combo_mosaic_panel_fit.setMinimumWidth(0)
        self.combo_mosaic_panel_fit.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.combo_mosaic_panel_align = QComboBox()
        self.combo_mosaic_panel_align.setToolTip(
            "Posição do texto no 3º espaço")
        self.combo_mosaic_panel_align.addItem("Texto topo", "top")
        self.combo_mosaic_panel_align.addItem("Texto meio", "middle")
        self.combo_mosaic_panel_align.addItem("Texto base", "bottom")
        self.combo_mosaic_panel_align.setCurrentIndex(1)
        self.combo_mosaic_panel_align.setMinimumWidth(0)
        self.combo_mosaic_panel_align.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        _panel_opt.addWidget(self.btn_mosaic_panel_bg)
        _panel_opt.addWidget(self.combo_mosaic_panel_fit, 1)
        _panel_opt.addWidget(self.combo_mosaic_panel_align, 1)
        left.addLayout(_panel_opt)
        # v1.7.0: várias fotos passando (1-10 s) ou uma estática
        _seq_row = QHBoxLayout()
        _seq_row.setSpacing(4)
        self.btn_mosaic_panel_pick_multi = QPushButton("Fotos… sequência")
        self.btn_mosaic_panel_pick_multi.setToolTip(
            "Escolher VÁRIAS fotos para a vertical 3 passar em "
            "sequência (uma só = foto estática)")
        self.spin_mosaic_panel_interval = QSpinBox()
        self.spin_mosaic_panel_interval.setRange(1, 10)
        self.spin_mosaic_panel_interval.setValue(5)
        self.spin_mosaic_panel_interval.setSuffix(" s/foto")
        self.spin_mosaic_panel_interval.setToolTip(
            "Tempo de cada foto da sequência (1 a 10 segundos)")
        self.btn_mosaic_panel_seq_play = QPushButton("⏸")
        self.btn_mosaic_panel_seq_play.setFixedWidth(36)
        self.btn_mosaic_panel_seq_play.setToolTip(
            "Pausar/retomar a passagem automática das fotos")
        self.btn_mosaic_panel_prev = QPushButton("⏮")
        self.btn_mosaic_panel_prev.setFixedWidth(36)
        self.btn_mosaic_panel_prev.setToolTip("Foto anterior")
        self.btn_mosaic_panel_next = QPushButton("⏭")
        self.btn_mosaic_panel_next.setFixedWidth(36)
        self.btn_mosaic_panel_next.setToolTip("Próxima foto")
        _seq_row.addWidget(self.btn_mosaic_panel_pick_multi, 1)
        _seq_row.addWidget(self.spin_mosaic_panel_interval)
        _seq_row.addWidget(self.btn_mosaic_panel_seq_play)
        _seq_row.addWidget(self.btn_mosaic_panel_prev)
        _seq_row.addWidget(self.btn_mosaic_panel_next)
        left.addLayout(_seq_row)
        left.addLayout(self._mosaic_space_setup_row(2))
        self.btn_mosaic_panel_pick_multi.clicked.connect(
            self._mosaic_panel_pick_multi)
        self.spin_mosaic_panel_interval.valueChanged.connect(
            self._mosaic_panel_interval_changed)
        self.btn_mosaic_panel_seq_play.clicked.connect(
            self._mosaic_panel_seq_toggle)
        self.btn_mosaic_panel_prev.clicked.connect(
            lambda: self._mosaic_panel_step(-1))
        self.btn_mosaic_panel_next.clicked.connect(
            lambda: self._mosaic_panel_step(1))
        self.edit_mosaic_panel_text = QTextEdit()
        self.edit_mosaic_panel_text.setPlaceholderText(
            "Texto do 3º espaço — escreva e muda na hora no telão…")
        self.edit_mosaic_panel_text.setToolTip(
            "Texto dinâmico do 3º espaço: atualiza ao vivo no PVW/telão")
        self.edit_mosaic_panel_text.setFixedHeight(58)
        self.edit_mosaic_panel_text.setMinimumWidth(0)
        left.addWidget(self.edit_mosaic_panel_text)
        _panel_font = QHBoxLayout()
        _panel_font.setSpacing(4)
        self.btn_mosaic_panel_text_color = QPushButton("Cor texto")
        self.btn_mosaic_panel_text_color.setToolTip(
            "Cor do texto do 3º espaço")
        self.btn_mosaic_panel_font_minus = QPushButton("Fonte −")
        self.btn_mosaic_panel_font_minus.setToolTip(
            "Diminuir a fonte do texto do 3º espaço")
        self.lbl_mosaic_panel_font = QLabel("54")
        self.lbl_mosaic_panel_font.setFixedWidth(34)
        self.lbl_mosaic_panel_font.setAlignment(Qt.AlignCenter)
        self.btn_mosaic_panel_font_plus = QPushButton("Fonte +")
        self.btn_mosaic_panel_font_plus.setToolTip(
            "Aumentar a fonte do texto do 3º espaço")
        _panel_font.addWidget(self.btn_mosaic_panel_text_color, 1)
        _panel_font.addWidget(self.btn_mosaic_panel_font_minus)
        _panel_font.addWidget(self.lbl_mosaic_panel_font)
        _panel_font.addWidget(self.btn_mosaic_panel_font_plus)
        left.addLayout(_panel_font)
        self.btn_mosaic_panel_pick.clicked.connect(
            self._mosaic_panel_pick)
        self.btn_mosaic_panel_clear.clicked.connect(
            self._mosaic_panel_clear)
        self.btn_mosaic_panel_bg.clicked.connect(
            self._mosaic_panel_pick_bg)
        self.btn_mosaic_panel_text_color.clicked.connect(
            self._mosaic_panel_pick_text_color)
        self.combo_mosaic_panel_fit.currentIndexChanged.connect(
            self._mosaic_panel_fit_changed)
        self.combo_mosaic_panel_align.currentIndexChanged.connect(
            self._mosaic_panel_align_changed)
        self.edit_mosaic_panel_text.textChanged.connect(
            self._mosaic_panel_text_changed)
        self.btn_mosaic_panel_font_minus.clicked.connect(
            lambda: self._mosaic_panel_font_delta(-4))
        self.btn_mosaic_panel_font_plus.clicked.connect(
            lambda: self._mosaic_panel_font_delta(4))
        mos_opt = QHBoxLayout()
        self.chk_mosaic_loop = QCheckBox("Repetir somente um vídeo (loop)")
        self.chk_mosaic_loop.setChecked(True)
        self.chk_mosaic_loop.setToolTip("No modo Somente um vídeo, ele repete ao terminar (a sequência tem o loop próprio dela)")
        self.combo_mosaic_fit = QComboBox()
        self.combo_mosaic_fit.setToolTip(
            "Encaixe na faixa vertical:\n"
            "Preencher = corta as laterais, sem distorcer\n"
            "Ajustar inteiro = vídeo completo com faixas escuras")
        self.combo_mosaic_fit.addItem("Preencher (cortar)", "crop")
        self.combo_mosaic_fit.addItem("Ajustar inteiro", "fit")
        self.combo_mosaic_fit.setMinimumWidth(0)
        self.combo_mosaic_fit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        mos_opt.addWidget(self.chk_mosaic_loop)
        mos_opt.addWidget(self.combo_mosaic_fit, 1)
        left.addLayout(mos_opt)
        # v1.7.3: diagnóstico discreto de reprodução do Monitor B
        # (fps real entregue + descartes) p/ o teste do Alan
        self.lbl_perf_b = QLabel("Monitor B: —")
        self.lbl_perf_b.setStyleSheet(
            "color:#7FA8C0; font-size:11px;")
        self.lbl_perf_b.setToolTip(
            "Ritmo real de frames entregues à tela no Monitor B e "
            "frames descartados pelo motor (excesso/atraso). "
            "Vídeo de 30 fps deve ficar perto de 30 fps aqui.")
        _gpu_row = QHBoxLayout()
        self.chk_gpu_b = QCheckBox("Motor GPU")
        self.chk_gpu_b.setChecked(bool(
            getattr(self, "_gpu_user_enabled", False)))
        self.chk_gpu_b.setEnabled(bool(GPU_WIDGET_OK))
        self.chk_gpu_b.setToolTip(
            "Monitor B na placa de vídeo (Iris Xe ou dedicada): "
            "vídeos/câmera compostos na GPU, sem degradar a "
            "resolução. Se falhar, volta sozinho ao motor CPU.")
        self.chk_gpu_b.setStyleSheet(
            "color:#9AD0FF; font-weight:700; font-size:11px;")
        self.chk_gpu_b.toggled.connect(
            lambda on: self._gpu_set_enabled(bool(on)))
        _gpu_row.addWidget(self.chk_gpu_b)
        _gpu_row.addWidget(self.lbl_perf_b, 1)
        left.addLayout(_gpu_row)
        # v1.6.4: sem volume geral — o som é por vídeo (Som 1/Som 2
        # debaixo de cada vídeo, independentes, nascendo mutados).
        self.chk_mosaic.toggled.connect(self._mosaic_set_enabled)
        self.btn_mosaic_play_all.clicked.connect(self._mosaic_play_all)
        self.btn_mosaic_pause_all.clicked.connect(self._mosaic_pause_all)
        self.chk_mosaic_loop.toggled.connect(
            lambda on: (setattr(self.capture, "mosaic_loop", bool(on)),
                        self._mosaic_apply_loop()))
        self.combo_mosaic_fit.currentIndexChanged.connect(
            self._mosaic_fit_changed)


        # estilo mínimo para botões não cortarem texto
        self.setStyleSheet(self.styleSheet() + """
            QPushButton {
                min-height: 28px;
                padding: 4px 10px;
            }
            QComboBox {
                min-height: 26px;
                padding: 2px 6px;
            }
        """)

        # controles captura — empilhados na coluna direita
        self.combo_cam = QComboBox()
        self.combo_cam.setMinimumWidth(100)
        right.addWidget(self.combo_cam)
        cap_row = QHBoxLayout()
        self.btn_cam_start = QPushButton("▶ Câmera")
        self.btn_cam_stop = QPushButton("⏹")
        self.btn_cap_image = QPushButton("Fundo IMG")
        self.btn_cap_image.setMinimumHeight(30)
        self.btn_cap_image.setToolTip("Galeria de imagens — fundo da composição (só fotos)")
        self.btn_cap_video_over = QPushButton("Vídeo sobre")
        self.btn_cap_video_over.setMinimumHeight(30)
        self.btn_cap_video_over.setToolTip(
            "Vídeo (ou imagem) POR CIMA do fundo — arraste e scroll para ajustar na mesma composição"
        )
        self.btn_cap_video_over.setStyleSheet(
            "QPushButton{background:#1A3040; color:#9AD0FF; font-weight:700; border:1px solid #3A6080;}"
        )
        self.btn_cap_clear_img = QPushButton("Limpar elementos…")
        self.btn_cap_clear_img.setMinimumHeight(30)
        self.btn_cap_clear_img.setToolTip(
            "Lista os elementos ativos na captura\n"
            "e permite apagar um específico ou todos"
        )
        self.btn_cap_clear_img.setStyleSheet(
            "QPushButton{background:#5A2838; color:#FFD0D8; font-weight:800;"
            " border:1px solid #A05060; border-radius:6px; padding:4px 8px;}"
            "QPushButton:hover{background:#6A3848;}"
        )
        self.btn_cap_bg = QPushButton("Fundo")
        self.btn_cap_bg.setToolTip("Cor de fundo ou imagem de fundo")
        self.combo_cam_shape = QComboBox()
        self.combo_cam_shape.setMinimumWidth(80)
        self.combo_cam_shape.setToolTip(
            "Formato da câmera sobre a imagem:\n"
            "Tela = 16:9  ·  Redondo = 360°  ·  Vertical = Instagram 9:16  ·  Quadrado = PiP"
        )
        self.combo_cam_shape.addItem("Tela", "full")
        self.combo_cam_shape.addItem("Redondo", "circle")
        self.combo_cam_shape.addItem("Vertical", "vertical")
        self.combo_cam_shape.addItem("Quadrado", "square")
        self.btn_cap_slides = QPushButton("Slides…")
        self.btn_cap_slides.setToolTip("Lista de fotos em sequência automática (3–10 s)")
        self.btn_cap_slides.setStyleSheet(
            "QPushButton{background:#1A3040; color:#9AD0FF; font-weight:700; border:1px solid #3A6080;}"
        )
        self.combo_slide_sec = QComboBox()
        self.combo_slide_sec.setToolTip("Intervalo entre fotos do slideshow")
        for sec in (3, 4, 5, 6, 7, 8, 9, 10):
            self.combo_slide_sec.addItem(f"{sec}s", sec)
        self.combo_slide_sec.setCurrentIndex(2)  # 5s
        self.combo_slide_fade = QComboBox()
        self.combo_slide_fade.setToolTip("Velocidade do fade entre fotos")
        for label, ms in (
            ("Fade off", 0),
            ("Fade 0,3s", 300),
            ("Fade 0,6s", 600),
            ("Fade 1s", 1000),
            ("Fade 1,5s", 1500),
            ("Fade 2s", 2000),
        ):
            self.combo_slide_fade.addItem(label, ms)
        self.combo_slide_fade.setCurrentIndex(2)  # 0,6s
        self.btn_slide_play = QPushButton("▶ Slides")
        self.btn_slide_play.setCheckable(True)
        self.btn_slide_play.setToolTip("Inicia / pausa o slideshow de fotos")
        self.btn_slide_play.setStyleSheet(
            "QPushButton{background:#1A2830; color:#8AD0A0; font-weight:800; border:1px solid #3A5058;}"
            "QPushButton:checked{background:#2A5040; color:#C0FFD0;}"
        )

        # --- linhas verticais (legíveis, aproveitam a coluna) ---
        r1 = QHBoxLayout()
        self.btn_cam_start.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.btn_cam_stop.setFixedWidth(40)
        r1.addWidget(self.btn_cam_start, 1)
        r1.addWidget(self.btn_cam_stop)
        right.addLayout(r1)

        r2 = QHBoxLayout()
        for b in (self.btn_cap_image, self.btn_cap_video_over):
            b.setMinimumWidth(0)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            r2.addWidget(b, 1)
        right.addLayout(r2)

        r3 = QHBoxLayout()
        for b in (self.btn_cap_slides, self.btn_slide_play):
            b.setMinimumWidth(0)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            r3.addWidget(b, 1)
        right.addLayout(r3)

        r4 = QHBoxLayout()
        self.combo_slide_sec.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.combo_slide_fade.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        r4.addWidget(QLabel("Slides"))
        r4.addWidget(self.combo_slide_sec, 1)
        r4.addWidget(self.combo_slide_fade, 1)
        right.addLayout(r4)

        r5 = QHBoxLayout()
        for b in (self.btn_cap_clear_img, self.btn_cap_bg):
            b.setMinimumWidth(0)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            r5.addWidget(b, 1)
        right.addLayout(r5)

        r6 = QHBoxLayout()
        r6.addWidget(QLabel("Câmera"))
        self.combo_cam_shape.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        r6.addWidget(self.combo_cam_shape, 1)
        right.addLayout(r6)

        # Formato só do vídeo/imagem SOBRE (PiP) — fundo em tela cheia evita travar
        self.combo_vid2_shape = QComboBox()
        self.combo_vid2_shape.setMinimumWidth(100)
        self.combo_vid2_shape.setToolTip(
            "Formato do vídeo/imagem SOBRE (PiP):\n"
            "Tela · Redondo · Vertical · Quadrado\n"
            "(o vídeo de fundo permanece em tela cheia para fluidez)"
        )
        self.combo_vid2_shape.addItem("Tela", "full")
        self.combo_vid2_shape.addItem("Redondo", "circle")
        self.combo_vid2_shape.addItem("Vertical", "vertical")
        self.combo_vid2_shape.addItem("Quadrado", "square")
        r6b = QHBoxLayout()
        r6b.addWidget(QLabel("Formato Sobre"))
        self.combo_vid2_shape.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        r6b.addWidget(self.combo_vid2_shape, 1)
        right.addLayout(r6b)

        # Texto só da captura (o texto do cronômetro fica no painel esquerdo)
        foot_cap = QHBoxLayout()
        # Texto captura — mesma lógica do Aviso (ao vivo + lista + idioma dinâmico)
        self.chk_footer_cap = QCheckBox("Texto captura")
        self.chk_footer_cap.setToolTip("Só no PVW/telão da captura — não vai para o cronômetro")
        self.chk_footer_cap.setStyleSheet("color:#9AD0FF; font-weight:700;")
        self.combo_cap_lang = QComboBox()
        for code, pack in LANG_PACKS.items():
            self.combo_cap_lang.addItem(pack["name"], code)
        self.combo_cap_lang.setCurrentIndex(0)
        self.combo_cap_lang.setMaximumHeight(28)
        self.combo_cap_lang.setMinimumWidth(100)
        self.combo_cap_lang.setToolTip("Idioma do texto da captura — troca na hora e atualiza o PVW")
        self.combo_cap_lang.setStyleSheet(
            "QComboBox{background:#0E1620; color:#C8D4E0; font-size:11px; border:1px solid #2A4050; border-radius:4px;}"
        )
        # texto da captura sempre ao vivo (sem checkbox)
        self.edit_footer_cap = QTextEdit()
        self.edit_footer_cap.setPlaceholderText(sys_str("pt", "cap_ph"))
        self.edit_footer_cap.setMaximumHeight(72)
        self.edit_footer_cap.setMinimumHeight(48)
        self.edit_footer_cap.setStyleSheet(
            "QTextEdit{background:#0E1620; color:#F0F4F8; border:1px solid #3A5060; border-radius:4px;}"
        )
        self.edit_footer_cap.setToolTip("Escreva e mude idioma com telão ligado ou desligado — o PVW da captura atualiza")
        self.spin_footer_cap_font = QSpinBox()
        self.spin_footer_cap_font.setRange(16, 200)
        self.spin_footer_cap_font.setValue(42)
        self.spin_footer_cap_font.setSuffix(" px")
        self.spin_footer_cap_font.setMinimumWidth(108)
        self.spin_footer_cap_font.setMinimumHeight(30)
        self.spin_footer_cap_font.setButtonSymbols(QSpinBox.UpDownArrows)
        self.spin_footer_cap_font.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.spin_footer_cap_font.setStyleSheet(
            "QSpinBox{"
            "  background:#0E1620; color:#F0F4F8; border:1px solid #3A5060;"
            "  border-radius:4px; padding:2px 22px 2px 8px; min-height:28px;"
            "}"
            "QSpinBox::up-button, QSpinBox::down-button{"
            "  width:18px; background:#1A2838; border:none;"
            "}"
            "QSpinBox::up-button:hover, QSpinBox::down-button:hover{"
            "  background:#2A4058;"
            "}"
            "QSpinBox::up-arrow{ width:8px; height:8px; }"
            "QSpinBox::down-arrow{ width:8px; height:8px; }"
        )
        self.btn_footer_cap_color = QPushButton("Cor")
        self.btn_footer_cap_color.setMinimumWidth(52)
        self.btn_footer_cap_color.setMinimumHeight(28)
        self.btn_footer_cap_color.setStyleSheet(
            f"background:{self.footer_cap_color}; color:#111; font-weight:800; padding:4px 10px;"
        )
        ft1 = QHBoxLayout()
        ft1.addWidget(self.chk_footer_cap)
        ft1.addWidget(self.combo_cap_lang, 1)
        right.addLayout(ft1)
        right.addWidget(self.edit_footer_cap)
        # ft2 (Tam/Cor) e foot_fmt (Fonte) vão logo abaixo do textbox — montados após criar foot_fmt
        ft2 = QHBoxLayout()
        ft2.addWidget(QLabel("Tam."))
        self.spin_footer_cap_font.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        ft2.addWidget(self.spin_footer_cap_font, 1)
        ft2.addWidget(self.btn_footer_cap_color)
        # Formatação do texto da captura
        foot_fmt = QHBoxLayout()
        self.combo_footer_cap_font = QComboBox()
        self.combo_footer_cap_font.setMinimumWidth(120)
        self.combo_footer_cap_font.setMinimumHeight(28)
        self.combo_footer_cap_font.setToolTip("Família da fonte")
        for fam in (
            "Segoe UI", "Arial", "Arial Black", "Calibri", "Cambria",
            "Consolas", "Courier New", "Georgia", "Impact", "Tahoma",
            "Times New Roman", "Trebuchet MS", "Verdana", "Comic Sans MS",
        ):
            self.combo_footer_cap_font.addItem(fam)
        self.chk_footer_cap_bold = QCheckBox("N")
        self.chk_footer_cap_bold.setChecked(True)
        self.chk_footer_cap_bold.setToolTip("Negrito")
        self.chk_footer_cap_bold.setStyleSheet("QCheckBox{font-weight:900; color:#F0F4F8;}")
        self.chk_footer_cap_bold.setMinimumHeight(28)
        self.chk_footer_cap_italic = QCheckBox("I")
        self.chk_footer_cap_italic.setToolTip("Itálico")
        self.chk_footer_cap_italic.setStyleSheet("QCheckBox{font-style:italic; color:#F0F4F8;}")
        self.chk_footer_cap_italic.setMinimumHeight(28)
        self.chk_footer_cap_underline = QCheckBox("S")
        self.chk_footer_cap_underline.setToolTip("Sublinhado")
        self.chk_footer_cap_underline.setStyleSheet("QCheckBox{text-decoration:underline; color:#F0F4F8;}")
        self.chk_footer_cap_underline.setMinimumHeight(28)
        self.combo_footer_cap_align = QComboBox()
        self.combo_footer_cap_align.setMinimumWidth(90)
        self.combo_footer_cap_align.setMinimumHeight(28)
        self.combo_footer_cap_align.setToolTip("Alinhamento do parágrafo")
        self.combo_footer_cap_align.addItem("Centro", "center")
        self.combo_footer_cap_align.addItem("Esquerda", "left")
        self.combo_footer_cap_align.addItem("Direita", "right")
        foot_fmt.addWidget(QLabel("Fonte"))
        foot_fmt.addWidget(self.combo_footer_cap_font, 1)
        foot_fmt.addWidget(self.chk_footer_cap_bold)
        foot_fmt.addWidget(self.chk_footer_cap_italic)
        foot_fmt.addWidget(self.chk_footer_cap_underline)
        foot_fmt.addWidget(self.combo_footer_cap_align)
        right.addLayout(foot_fmt)
        right.addLayout(ft2)
        # Lista de frases da captura (igual ao Aviso)
        cap_hist = QHBoxLayout()
        self.combo_cap_preset = QComboBox()
        self.combo_cap_preset.setMinimumWidth(80)
        self.combo_cap_preset.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.combo_cap_preset.setToolTip("Lista de tudo que foi escrito no texto da captura (por idioma)")
        self.btn_cap_save = QPushButton("Salvar frase")
        self.btn_cap_load = QPushButton("Usar")
        self.btn_cap_del = QPushButton("Apagar")
        for b in (self.btn_cap_save, self.btn_cap_load, self.btn_cap_del):
            b.setMaximumHeight(28)
        cap_hist.addWidget(self.combo_cap_preset, 1)
        cap_hist.addWidget(self.btn_cap_save)
        cap_hist.addWidget(self.btn_cap_load)
        cap_hist.addWidget(self.btn_cap_del)
        right.addLayout(cap_hist)

        # Linha fina: fila de vídeo — botões compactos, mesma altura, ícones nítidos
        vidq = QHBoxLayout()
        vidq.setSpacing(5)
        vidq.setContentsMargins(0, 2, 0, 2)
        _row_h = 32
        _btn3d = (
            "QPushButton{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #3A4A5C, stop:0.45 #243040, stop:1 #141C28);"
            "  color:#F2F6FA;"
            "  font-size:18px;"
            "  font-weight:900;"
            "  border:1px solid #6A7A8C;"
            "  border-top:1px solid #9AAABC;"
            "  border-bottom:2px solid #060A10;"
            "  border-radius:7px;"
            "  padding:2px 6px;"
            "}"
            "QPushButton:hover{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #4A5A6C, stop:1 #243040);"
            "  color:#FFFFFF;"
            "}"
            "QPushButton:pressed{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #1A2430, stop:1 #2A3848);"
            "  border-bottom:1px solid #6A7A8C;"
            "  padding-top:4px;"
            "}"
        )
        self.btn_vidq_add = QPushButton("＋ Vídeos")
        self.btn_vidq_add.setFixedHeight(_row_h)
        self.btn_vidq_add.setMinimumWidth(88)
        self.btn_vidq_add.setMaximumWidth(110)
        self.btn_vidq_add.setToolTip("Adiciona um ou vários vídeos à fila (Vídeo sobre)")
        self.btn_vidq_add.setStyleSheet(
            _btn3d.replace("font-size:18px;", "font-size:12px;").replace(
                "color:#F2F6FA;", "color:#9AD0FF;"
            )
        )
        self.combo_vidq_mode = QComboBox()
        self.combo_vidq_mode.setFixedHeight(_row_h)
        self.combo_vidq_mode.setMinimumWidth(100)
        self.combo_vidq_mode.setMaximumWidth(120)
        self.combo_vidq_mode.setToolTip("Modo da fila de vídeo sobre")
        self.combo_vidq_mode.addItem("Um só", "one")
        self.combo_vidq_mode.addItem("Sequencial", "seq")
        self.combo_vidq_mode.addItem("Loop fila", "loop")
        self.combo_vidq_mode.setStyleSheet(
            "QComboBox{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #3A4A5C, stop:1 #141C28);"
            "  color:#F2F6FA; font-size:12px; font-weight:700;"
            "  border:1px solid #6A7A8C; border-top:1px solid #9AAABC;"
            "  border-bottom:2px solid #060A10; border-radius:7px; padding:2px 8px;"
            "}"
            "QComboBox::drop-down{border:none; width:18px;}"
            "QComboBox QAbstractItemView{background:#1A2430; color:#F0F4F8; selection-background-color:#2A4058;}"
        )
        self.btn_vidq_prev = QPushButton("⏮")
        self.btn_vidq_play = QPushButton("▶")
        self.btn_vidq_pause = QPushButton("⏸")
        self.btn_vidq_stop = QPushButton("⏹")
        self.btn_vidq_next = QPushButton("⏭")
        for b in (self.btn_vidq_prev, self.btn_vidq_play, self.btn_vidq_pause,
                  self.btn_vidq_stop, self.btn_vidq_next):
            b.setFixedHeight(_row_h)
            b.setMinimumWidth(40)
            b.setMaximumWidth(56)
            b.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            b.setStyleSheet(_btn3d)
        self.btn_vidq_prev.setToolTip("Anterior na fila")
        self.btn_vidq_play.setToolTip("Play do vídeo sobre / fila")
        self.btn_vidq_pause.setToolTip("Pause")
        self.btn_vidq_stop.setToolTip("Stop e volta ao início do item")
        self.btn_vidq_next.setToolTip("Próximo na fila")
        self.btn_vidq_clear = QPushButton("✕")
        self.btn_vidq_clear.setFixedHeight(_row_h)
        self.btn_vidq_clear.setFixedWidth(36)
        self.btn_vidq_clear.setToolTip("Limpa a fila")
        self.btn_vidq_clear.setStyleSheet(
            "QPushButton{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #4A3038, stop:1 #201018);"
            "  color:#F0A0A0; font-size:14px; font-weight:900;"
            "  border:1px solid #6A4050; border-bottom:2px solid #100808;"
            "  border-radius:7px;"
            "}"
        )
        self.lbl_vidq = QLabel("Fila vazia")
        self.lbl_vidq.setStyleSheet("color:#B0C8D8; font-size:13px; font-weight:700;")
        self.lbl_vidq.setMinimumWidth(90)
        self.lbl_vidq.setMaximumWidth(200)
        # Uma linha horizontal alinhada: add + modo + player + label
        vrow = QHBoxLayout()
        vrow.setSpacing(4)
        self.btn_vidq_add.setFixedHeight(_row_h)
        self.btn_vidq_add.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.combo_vidq_mode.setFixedHeight(_row_h)
        self.combo_vidq_mode.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        # v1.3.1 (responsivo): duas linhas — numa só linha a fileira tinha
        # ~500 px e cortava os controles em janelas estreitas.
        vrow.addWidget(self.btn_vidq_add)
        vrow.addWidget(self.combo_vidq_mode)
        self.lbl_vidq.setFixedHeight(_row_h)
        vrow.addWidget(self.lbl_vidq, 1)
        right.addLayout(vrow)
        vrow2 = QHBoxLayout()
        vrow2.setSpacing(4)
        for b in (self.btn_vidq_prev, self.btn_vidq_play, self.btn_vidq_pause,
                  self.btn_vidq_stop, self.btn_vidq_next, self.btn_vidq_clear):
            b.setFixedHeight(_row_h)
            b.setMinimumWidth(32)
            b.setMaximumWidth(40)
            b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            vrow2.addWidget(b)
        vrow2.addStretch(1)
        right.addLayout(vrow2)
        # Tempo total da fila + regressivo (discreto)
        # Timeline: soma das durações dos vídeos em sequência (largura total)
        tl_row = QHBoxLayout()
        tl_row.setSpacing(6)
        tl_row.setContentsMargins(0, 2, 0, 2)
        self.lbl_vidq_total = QLabel("Timeline · 0 vídeo · 00:00")
        self.lbl_vidq_total.setObjectName("timelineTotalLabel")
        self.lbl_vidq_total.setStyleSheet(
            "QLabel#timelineTotalLabel{color:#EAFBFF; font-size:12px; font-weight:900;"
            " background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #203F59,stop:0.48 #142A40,stop:1 #091522);"
            " border:1px solid #39BDF0; border-top:1px solid #9BEAFF; border-bottom:2px solid #030A12;"
            " border-radius:7px; padding:5px 10px;}"
        )
        self.lbl_vidq_total.setMinimumHeight(30)
        self.lbl_vidq_total.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.lbl_vidq_current = QLabel("VÍDEO ATUAL 00:00  ·  FALTAM 00:00")
        self.lbl_vidq_current.setObjectName("timelineCurrentLabel")
        self.lbl_vidq_current.setAlignment(Qt.AlignCenter)
        self.lbl_vidq_current.setMinimumHeight(30)
        self.lbl_vidq_current.setMinimumWidth(190)
        self.lbl_vidq_current.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Fixed)
        self.lbl_vidq_current.setStyleSheet(
            "QLabel#timelineCurrentLabel{color:#FFF7D6; font:900 12px 'Consolas';"
            " background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #6C4B12,stop:0.5 #38280C,stop:1 #1C1306);"
            " border:1px solid #F5C451; border-top:1px solid #FFF0A8; border-bottom:2px solid #120C03;"
            " border-radius:7px; padding:5px 8px;}"
        )
        self.lbl_vidq_current.setToolTip("Tempo decorrido do vídeo atual e tempo restante até o fim deste vídeo")
        self.lbl_vidq_total.setToolTip(
            "Tempo TOTAL da fila sequencial = soma da duração de cada vídeo.\n"
            "Ex.: 3 vídeos de 2min = Timeline 06:00"
        )
        self.bar_vidq_timeline = QProgressBar()
        self.bar_vidq_timeline.setRange(0, 1000)
        self.bar_vidq_timeline.setValue(0)
        self.bar_vidq_timeline.setTextVisible(False)
        self.bar_vidq_timeline.setFixedHeight(10)
        self.bar_vidq_timeline.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.bar_vidq_timeline.setStyleSheet(
            "QProgressBar{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #050B13,stop:1 #1B2C40);"
            " border:1px solid #4A86A8; border-top:1px solid #8ADFFF; border-bottom:2px solid #03070C; border-radius:5px;}"
            "QProgressBar::chunk{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            " stop:0 #00E5A8, stop:0.35 #00C8FF, stop:0.72 #5D75FF, stop:1 #C65CFF);"
            " border:1px solid #A6FFF0; border-radius:4px;}"
        )
        self.bar_vidq_timeline.setToolTip("Progresso da fila sequencial (posição no tempo total)")
        # v1.3.1 (responsivo): rótulos empilhados — lado a lado a fileira
        # tinha ~540 px e cortava os controles em janelas estreitas.
        self.lbl_vidq_total.setWordWrap(True)
        self.lbl_vidq_total.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.lbl_vidq_current.setWordWrap(True)
        self.lbl_vidq_current.setMinimumWidth(0)
        self.lbl_vidq_current.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tl_col = QVBoxLayout()
        tl_col.setSpacing(3)
        tl_col.addWidget(self.lbl_vidq_total)
        tl_col.addWidget(self.lbl_vidq_current)
        tl_col.addWidget(self.bar_vidq_timeline)
        tl_row.addLayout(tl_col, 1)
        right.addLayout(tl_row)

        # Volume + VU + Mute (vídeos da captura)
        vol_row = QHBoxLayout()
        vol_row.setSpacing(6)
        vol_row.setContentsMargins(0, 2, 0, 4)
        self.btn_cap_mute = QPushButton("🔊")
        self.btn_cap_mute.setCheckable(True)
        self.btn_cap_mute.setFixedSize(36, 28)
        self.btn_cap_mute.setToolTip("Mute / som dos vídeos da captura")
        self.btn_cap_mute.setStyleSheet(
            "QPushButton{background:#1A2430; color:#C0D8E8; border:1px solid #3A5060;"
            " border-radius:6px; font-size:14px;}"
            "QPushButton:checked{background:#402020; color:#FF8080; border:1px solid #804040;}"
        )
        self.slider_cap_vol = QSlider(Qt.Horizontal)
        self.slider_cap_vol.setRange(0, 100)
        self.slider_cap_vol.setValue(80)
        self.slider_cap_vol.setMinimumWidth(80)
        self.slider_cap_vol.setMaximumHeight(28)
        self.slider_cap_vol.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.slider_cap_vol.setToolTip("Volume dos vídeos (fundo + sobre)")
        self.slider_cap_vol.setStyleSheet(
            "QSlider::groove:horizontal{height:6px; background:#1A2430; border-radius:3px;}"
            "QSlider::handle:horizontal{width:14px; margin:-5px 0; background:#40C0A0;"
            " border-radius:7px; border:1px solid #80F0D0;}"
            "QSlider::sub-page:horizontal{background:#2A8060; border-radius:3px;}"
        )
        self.lbl_cap_vol = QLabel("80%")
        self.lbl_cap_vol.setFixedWidth(36)
        self.lbl_cap_vol.setStyleSheet("color:#9AB0C0; font-size:11px; font-weight:700;")
        self.bar_cap_vu = QProgressBar()
        self.bar_cap_vu.setRange(0, 100)
        self.bar_cap_vu.setValue(0)
        self.bar_cap_vu.setTextVisible(False)
        self.bar_cap_vu.setFixedHeight(14)
        self.bar_cap_vu.setMinimumWidth(60)
        self.bar_cap_vu.setMaximumWidth(120)
        self.bar_cap_vu.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.bar_cap_vu.setToolTip("VU — nível de saída (volume × reprodução)")
        self.bar_cap_vu.setStyleSheet(
            "QProgressBar{background:#101820; border:1px solid #2A4050; border-radius:3px;}"
            "QProgressBar::chunk{background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            "  stop:0 #20C060, stop:0.7 #E0C020, stop:1 #E04040); border-radius:2px;}"
        )
        vol_row.addWidget(self.btn_cap_mute)
        vol_row.addWidget(self.slider_cap_vol, 2)
        vol_row.addWidget(self.lbl_cap_vol)
        vol_row.addWidget(self.bar_cap_vu, 1)
        right.addLayout(vol_row)

        # Entrada de áudio da captura (HDMI/USB) — mute usa o mesmo botão 🔊
        aud_row = QHBoxLayout()
        aud_row.setSpacing(6)
        aud_row.addWidget(QLabel("Áudio captura"))
        self.combo_cap_audio = QComboBox()
        self.combo_cap_audio.setMinimumWidth(120)
        self.combo_cap_audio.setToolTip(
            "Entrada de áudio da placa/câmera (HDMI/USB).\n"
            "Mute e volume usam os controles acima (🔊 / slider)."
        )
        self.combo_cap_audio.addItem("Sem áudio de câmera", None)
        aud_row.addWidget(self.combo_cap_audio, 1)
        right.addLayout(aud_row)

        cap_row2 = QHBoxLayout()
        self.chk_cap_overlay_crono = QCheckBox("Crono")
        self.chk_cap_overlay_crono.setChecked(True)
        self.chk_cap_overlay_crono.setMinimumHeight(28)
        self.chk_cap_overlay_clock = QCheckBox("Relógio")
        self.chk_cap_overlay_clock.setChecked(True)
        self.chk_cap_overlay_clock.setMinimumHeight(28)
        self.chk_bg_loop = QCheckBox("Loop vídeo")
        self.chk_bg_loop.setChecked(False)
        self.chk_bg_loop.setToolTip(
            "Marcado: o vídeo de fundo (e item único) repete.\n"
            "Desmarcado: reproduz uma vez e PARA no fim."
        )
        self.chk_bg_loop.setStyleSheet("color:#8AD0A0; font-weight:700;")
        self.combo_cap_fill = QComboBox()
        self.combo_cap_fill.setMinimumWidth(100)
        self.combo_cap_fill.setMinimumHeight(28)
        self.combo_cap_fill.addItem("Preencher tela (sem cortar)", "fill")
        self.combo_cap_fill.addItem("Fit 16:9 (faixas pretas)", "fit")
        self.combo_cap_fill.addItem("Esticar", "stretch")
        self.combo_cap_fill.setCurrentIndex(0)  # preencher sem faixas e sem cortar cantos
        self.combo_cap_mon = QComboBox()
        self.combo_cap_mon.setMinimumWidth(120)
        self.combo_cap_mon.setMinimumHeight(28)
        self.btn_proj_cap = QPushButton("→ Telão")
        self.btn_proj_cap.setMinimumHeight(30)
        self.btn_proj_cap.setMinimumWidth(90)
        self.btn_cap_blackout = self._make_blackout_btn(
            "Blackout só do Monitor B (captura/mosaico)")
        self.btn_close_cap = QPushButton("Fechar")
        self.btn_close_cap.setMinimumHeight(30)
        self.btn_close_cap.setMinimumWidth(70)
        ov = QHBoxLayout()
        for w in (self.chk_cap_overlay_crono, self.chk_cap_overlay_clock, self.chk_bg_loop):
            ov.addWidget(w)
        ov.addStretch(1)
        right.addLayout(ov)
        pr1 = QHBoxLayout()
        self.combo_cap_fill.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        pr1.addWidget(self.combo_cap_fill, 1)
        self.combo_cap_mon.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        pr1.addWidget(self.combo_cap_mon, 2)
        right.addLayout(pr1)
        # v1.6.3: debaixo do "→ Telão" da captura, o botão de desligar
        # só a tela da captura (amarelo claro -> vermelho acionado)
        self.btn_off_cap = self._make_screen_off_btn(
            "cap", "tela da captura (Monitor B)")
        # v1.7.0: trio do Monitor B alinhado à direita (mesmo
        # tamanho/coluna dos outros monitores); Fechar à esquerda
        pr2 = QHBoxLayout()
        self.btn_close_cap.setMinimumWidth(0)
        self.btn_close_cap.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        pr2.addWidget(self.btn_close_cap, 1, Qt.AlignTop)
        pr2.addLayout(self._telao_btn_column(
            self.btn_proj_cap, self.btn_off_cap, self.btn_cap_blackout))
        right.addLayout(pr2)

        # Play/pause discreto do cronômetro SÓ da captura
        cap_play = QHBoxLayout()
        cap_play.setSpacing(5)
        cap_play.setContentsMargins(0, 2, 0, 2)
        _cap_h = 32
        _cap3d = (
            "QPushButton{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #3A4A5C, stop:0.45 #243040, stop:1 #141C28);"
            "  color:#F2F6FA;"
            "  font-size:14px;"
            "  font-weight:900;"
            "  border:1px solid #6A7A8C;"
            "  border-top:1px solid #9AAABC;"
            "  border-bottom:2px solid #060A10;"
            "  border-radius:7px;"
            "  padding:2px 8px;"
            "  min-height:28px;"
            "}"
            "QPushButton:hover{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #4A5A6C, stop:1 #243040);"
            "  color:#FFFFFF;"
            "}"
            "QPushButton:pressed{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #1A2430, stop:1 #2A3848);"
            "  border-bottom:1px solid #6A7A8C;"
            "  padding-top:4px;"
            "}"
            "QPushButton:checked{"
            "  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            "    stop:0 #2AD4A8, stop:1 #0A8060);"
            "  color:#062018;"
            "  border:1px solid #60F0C0;"
            "  border-bottom:2px solid #044030;"
            "}"
        )
        self.btn_cap_play = QPushButton("▶")
        self.btn_cap_play.setCheckable(True)
        self.btn_cap_play.setFixedHeight(_cap_h)
        self.btn_cap_play.setMinimumWidth(40)
        self.btn_cap_play.setMaximumWidth(48)
        self.btn_cap_play.setToolTip("Iniciar / pausar cronômetro do overlay da captura (independente)")
        self.btn_cap_play.setStyleSheet(_cap3d.replace("font-size:14px;", "font-size:16px;"))
        # dígitos do cronômetro da captura (clique cima/baixo + scroll do mouse)
        _dig_ss = (
            "color:#00FFCC; background:#0A1218; border:2px solid #1A3A40;"
            "border-radius:6px; padding:1px;"
        )
        self.dig_cap_min_dez = DigitoCronometro(600, self, seconds_attr="total_seconds_cap")
        self.dig_cap_min_uni = DigitoCronometro(60, self, seconds_attr="total_seconds_cap")
        self.dig_cap_seg_dez = DigitoCronometro(10, self, seconds_attr="total_seconds_cap")
        self.dig_cap_seg_uni = DigitoCronometro(1, self, seconds_attr="total_seconds_cap")
        for d in (self.dig_cap_min_dez, self.dig_cap_min_uni, self.dig_cap_seg_dez, self.dig_cap_seg_uni):
            try:
                # v1.7.2: MESMO tamanho/visual do cronômetro
                # principal (antes teto menor = espalhado/menor)
                d.applySize(104, 120, 77)
            except Exception:
                d.setFixedSize(104, 120)
            d.setToolTip("Cima: +  ·  Baixo: −  ·  Scroll do mouse: ± neste dígito")
        self._sep_cap_colon = QLabel(":")
        self._sep_cap_colon.setAlignment(Qt.AlignCenter)
        self._sep_cap_colon.setFixedSize(32, 120)
        self._sep_cap_colon.setStyleSheet(
            "color:#00FFCC; font-family:Consolas,'Courier New'; font-size:77px; font-weight:900;"
        )
        dig_cap_row = QHBoxLayout()
        dig_cap_row.setSpacing(3)
        dig_cap_row.setContentsMargins(0, 2, 0, 2)
        dig_cap_row.setAlignment(Qt.AlignCenter)
        dig_cap_row.addStretch(1)
        for w in (self.dig_cap_min_dez, self.dig_cap_min_uni, self._sep_cap_colon,
                  self.dig_cap_seg_dez, self.dig_cap_seg_uni):
            dig_cap_row.addWidget(w)
        dig_cap_row.addStretch(1)
        dig_cap_wrap = QWidget()
        dig_cap_wrap.setLayout(dig_cap_row)
        dig_cap_wrap.setToolTip("Ajuste cada dígito: clique cima/baixo ou scroll do mouse")

        # cores do overlay (crono / relógio) — botões com a cor atual
        self.btn_color_crono_cap = QPushButton("Crono")
        self.btn_color_crono_cap.setFixedHeight(_cap_h)
        self.btn_color_crono_cap.setMinimumWidth(56)
        self.btn_color_crono_cap.setMaximumWidth(72)
        self.btn_color_crono_cap.setToolTip("Cor do cronômetro no overlay da captura")
        self.btn_color_clock_cap = QPushButton("Relógio")
        self.btn_color_clock_cap.setFixedHeight(_cap_h)
        self.btn_color_clock_cap.setMinimumWidth(56)
        self.btn_color_clock_cap.setMaximumWidth(72)
        self.btn_color_clock_cap.setToolTip("Cor do relógio no overlay da captura")
        try:
            self._style_cap_color_btn(self.btn_color_crono_cap, getattr(self, "color_crono_cap", "#00FFCC"))
            self._style_cap_color_btn(self.btn_color_clock_cap, getattr(self, "color_clock_cap", "#FFFFFF"))
        except Exception:
            pass

        self.btn_cap_zoom_out = QPushButton("−")
        self.btn_cap_zoom_in = QPushButton("+")
        self.btn_cap_reset_media = QPushButton("↺")
        for b in (self.btn_cap_zoom_out, self.btn_cap_zoom_in, self.btn_cap_reset_media):
            b.setFixedHeight(_cap_h)
            b.setMinimumWidth(36)
            b.setMaximumWidth(44)
            b.setStyleSheet(_cap3d.replace("font-size:14px;", "font-size:16px;"))
        self.btn_cap_zoom_out.setToolTip("Zoom câmera −")
        self.btn_cap_zoom_in.setToolTip("Zoom câmera +")
        self.btn_cap_reset_media.setToolTip("Reset posição/zoom da câmera")
        lbl_sz = QLabel("Cam")
        lbl_sz.setStyleSheet("color:#8AA0B0; font-size:11px; font-weight:700;")
        self.slider_cam_size = QSlider(Qt.Horizontal)
        self.slider_cam_size.setRange(6, 300)
        self.slider_cam_size.setValue(42)
        self.slider_cam_size.setMinimumWidth(80)
        self.slider_cam_size.setMaximumHeight(28)
        self.slider_cam_size.setToolTip(
            "Tamanho da câmera sobre o fundo (8%–150%)\n"
            "Scroll no PVW também ajusta · fundo continua visível"
        )
        self.slider_cam_size.setStyleSheet(
            "QSlider::groove:horizontal{height:6px;background:#2A3840;border-radius:3px;}"
            "QSlider::handle:horizontal{width:14px;margin:-5px 0;background:#5AC8FA;"
            "  border:1px solid #8AD8FF; border-radius:7px;}"
            "QSlider::sub-page:horizontal{background:#3A6A8A;border-radius:3px;}"
        )
        self.lbl_cam_size = QLabel("42%")
        self.lbl_cam_size.setFixedWidth(36)
        self.lbl_cam_size.setStyleSheet("color:#9AD0FF; font-size:11px; font-weight:800;")
        self.btn_cam_pip = QPushButton("PiP")
        self.btn_cam_pip.setFixedHeight(_cap_h)
        self.btn_cam_pip.setMinimumWidth(44)
        self.btn_cam_pip.setMaximumWidth(52)
        self.btn_cam_pip.setToolTip("Câmera pequena no canto — fundo bem visível")
        self.btn_cam_pip.setStyleSheet(
            _cap3d.replace("font-size:14px;", "font-size:12px;").replace(
                "color:#F2F6FA;", "color:#9AD0FF;"
            )
        )
        # v1.3.1 (responsivo): três linhas — numa só linha a fileira tinha
        # ~825 px (play + dígitos da captura + cores + zoom + slider + PiP)
        # e cortava os controles em janelas estreitas.
        crow = QHBoxLayout()
        crow.setSpacing(4)
        crow.addWidget(dig_cap_wrap, 1)
        right.addLayout(crow)
        crow2 = QHBoxLayout()
        crow2.setSpacing(4)
        crow2.addWidget(self.btn_cap_play)
        for w in (self.btn_color_crono_cap, self.btn_color_clock_cap,
                  self.btn_cap_zoom_out, self.btn_cap_zoom_in, self.btn_cap_reset_media):
            try:
                w.setFixedHeight(_cap_h)
            except Exception:
                pass
            crow2.addWidget(w)
        crow2.addWidget(self.btn_cam_pip)
        right.addLayout(crow2)
        crow3 = QHBoxLayout()
        crow3.setSpacing(4)
        crow3.addWidget(lbl_sz)
        self.slider_cam_size.setFixedHeight(22)
        crow3.addWidget(self.slider_cam_size, 1)
        crow3.addWidget(self.lbl_cam_size)
        right.addLayout(crow3)

        # --- Dia da semana (após captura, alinhado ao 3º PVW) ---
        self._section_c_header = self._h(
            "DIA DA SEMANA (independente)", highlight=True, tone="green")
        left.addWidget(self._section_c_header)
        wd_row = QHBoxLayout()
        self.combo_weekday_mon = QComboBox()
        wd_row.addWidget(self.combo_weekday_mon, 1)
        self.btn_proj_weekday = QPushButton("→ Telão")
        self.btn_off_weekday = self._make_screen_off_btn(
            "weekday", "tela do dia/data/hora (Monitor C)")
        self.btn_weekday_blackout = self._make_blackout_btn(
            "Blackout só do Monitor C (dia/data/hora)")
        wd_row.addLayout(self._telao_btn_column(
            self.btn_proj_weekday, self.btn_off_weekday,
            self.btn_weekday_blackout))
        left.addLayout(wd_row)
        # v1.7.2: cores individuais do Monitor C JUNTAS e
        # grandes, logo no topo da seção — o Alan não achou os
        # botões (dia na 1ª linha do grid, data/relógio na
        # linha 7, fora da vista). Um botão para cada escrita:
        _lbl_cores_c = QLabel("Cores da escrita do Monitor C:")
        _lbl_cores_c.setStyleSheet(
            "color:#9AE8B0; font-weight:800; font-size:12px;")
        left.addWidget(_lbl_cores_c)
        self._row_cores_c = QHBoxLayout()
        self._row_cores_c.setSpacing(4)
        left.addLayout(self._row_cores_c)
        wd_cfg = QGridLayout()
        self.spin_weekday_size = QSpinBox()
        self.spin_weekday_size.setRange(24, 900)
        self.spin_weekday_size.setValue(self.weekday_font_size)
        self.spin_weekday_size.setMinimumWidth(88)
        self.spin_weekday_size.setSuffix(" px")
        self.btn_weekday_color = QPushButton("Cor do dia da semana")
        self.btn_weekday_color.setFixedHeight(38)
        self.btn_weekday_color.setToolTip(
            "Escolher a cor só do DIA DA SEMANA do Monitor C")
        self.btn_weekday_color.setStyleSheet(
            f"background:{self.weekday_color}; color:#000; font-weight:700;"
        )
        self.btn_weekday_pick = QPushButton("…")
        self.btn_weekday_pick.setFixedWidth(32)
        self.btn_weekday_pick.setFixedHeight(38)
        self.btn_weekday_pick.setToolTip(
            "Girar cores prontas do dia da semana")
        self.combo_weekday_font = QComboBox()
        for fam in ("Segoe UI", "Arial", "Consolas", "Tahoma", "Georgia", "Verdana", "Impact", "Comic Sans MS"):
            self.combo_weekday_font.addItem(fam)
        self.chk_weekday_bold = QCheckBox("Negrito")
        self.chk_weekday_bold.setChecked(True)
        self.chk_weekday_italic = QCheckBox("Itálico")
        self.btn_weekday_close = QPushButton("Fechar")
        wd_cfg.addWidget(QLabel("Tamanho dia"), 0, 0)
        wd_cfg.addWidget(self.spin_weekday_size, 0, 1)
        self._row_cores_c.addWidget(self.btn_weekday_color, 1)
        self._row_cores_c.addWidget(self.btn_weekday_pick)
        wd_cfg.addWidget(self.combo_weekday_font, 1, 0, 1, 2)
        wd_cfg.addWidget(self.chk_weekday_bold, 1, 2)
        wd_cfg.addWidget(self.chk_weekday_italic, 1, 3)
        # Fundo do Painel C (MONITOR C) — mesmas opções do Painel A (2 cores)
        _btn_c_qss = (
            "QPushButton{{background:{bg}; color:{fg}; font-weight:800; "
            "padding:4px 10px; min-height:28px; border:1px solid #4A5A6A; border-radius:5px;}}"
        )
        self.btn_bg_color_c = QPushButton("Topo")
        self.btn_bg_color_c.setToolTip("Cor da faixa SUPERIOR do MONITOR C")
        self.btn_bg_color_c.setStyleSheet(
            _btn_c_qss.format(bg=self.bg_color_c, fg="#fff")
        )
        self.btn_bg_pick_c = QPushButton("…")
        self.btn_bg_pick_c.setFixedWidth(32)
        self.btn_bg_pick_c.setMinimumHeight(28)
        self.btn_bg_pick_c.setToolTip("Escolher cor do topo do Painel C")
        self.chk_bg_dual_c = QCheckBox("2 cores")
        self.chk_bg_dual_c.setToolTip(
            "Duas faixas horizontais no Painel C (topo + baixo), como no Painel A"
        )
        self.chk_bg_dual_c.setChecked(bool(self.bg_dual_c))
        self.chk_bg_dual_c.setStyleSheet("color:#9AD0FF; font-weight:700;")
        self.btn_bg_color_c2 = QPushButton("Baixo")
        self.btn_bg_color_c2.setToolTip("Cor da faixa INFERIOR do MONITOR C")
        self.btn_bg_color_c2.setStyleSheet(
            _btn_c_qss.format(bg=self.bg_color_c_bottom, fg="#fff")
        )
        self.btn_bg_pick_c2 = QPushButton("…")
        self.btn_bg_pick_c2.setFixedWidth(32)
        self.btn_bg_pick_c2.setMinimumHeight(28)
        self.btn_bg_pick_c2.setToolTip("Escolher cor da faixa de baixo do Painel C")
        self.spin_bg_split_c = QSpinBox()
        self.spin_bg_split_c.setRange(30, 90)
        self.spin_bg_split_c.setValue(int(round(self.bg_split_c * 100)))
        self.spin_bg_split_c.setSuffix(" %")
        self.spin_bg_split_c.setToolTip("Altura da faixa de cima no Painel C. O resto é a faixa de baixo.")
        self.spin_bg_split_c.setFixedWidth(78)
        self.spin_bg_split_c.setMinimumHeight(28)
        self.spin_bg_split_c.setButtonSymbols(QSpinBox.UpDownArrows)
        self.spin_bg_split_c.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.btn_bg_image_c = QPushButton("Img")
        self.btn_bg_image_c.setMinimumHeight(28)
        self.btn_bg_image_c.setToolTip("Imagem de fundo do MONITOR C (fica atrás do dia/data/hora/texto)")
        self.btn_bg_image_c.setStyleSheet(
            "QPushButton{background:#1A4030; color:#C8F0D8; font-weight:800; "
            "border:1px solid #3A7050; border-radius:5px; min-height:28px; padding:4px 8px;}"
        )
        self.btn_bg_clear_c = QPushButton("✕")
        self.btn_bg_clear_c.setFixedWidth(28)
        self.btn_bg_clear_c.setMinimumHeight(28)
        self.btn_bg_clear_c.setToolTip("Remove imagem de fundo do Painel C (mantém as cores)")
        # Linhas horizontais limpas (evita célula vazia / faixa preta no grid)
        lbl_c_top = QLabel("Fundo C · topo")
        lbl_c_top.setStyleSheet("color:#C8D4E0; background:transparent; border:none;")
        lbl_c_bot = QLabel("Fundo C · baixo")
        lbl_c_bot.setStyleSheet("color:#C8D4E0; background:transparent; border:none;")
        row_c_top = QHBoxLayout()
        row_c_top.setSpacing(6)
        row_c_top.setContentsMargins(0, 2, 0, 2)
        row_c_top.addWidget(lbl_c_top)
        row_c_top.addWidget(self.btn_bg_color_c, 1)
        row_c_top.addWidget(self.btn_bg_pick_c)
        row_c_top.addWidget(self.chk_bg_dual_c)
        row_c_top.addWidget(self.btn_bg_clear_c)
        row_c_bot = QHBoxLayout()
        row_c_bot.setSpacing(6)
        row_c_bot.setContentsMargins(0, 2, 0, 2)
        row_c_bot.addWidget(lbl_c_bot)
        row_c_bot.addWidget(self.btn_bg_color_c2, 1)
        row_c_bot.addWidget(self.btn_bg_pick_c2)
        row_c_bot.addWidget(self.spin_bg_split_c)
        row_c_bot.addWidget(self.btn_bg_image_c)
        # Encaixa as duas linhas no grid sem células órfãs
        wrap_c = QWidget()
        wrap_c.setStyleSheet("background:transparent; border:none;")
        wrap_c_l = QVBoxLayout(wrap_c)
        wrap_c_l.setContentsMargins(0, 4, 0, 2)
        wrap_c_l.setSpacing(4)
        wrap_c_l.addLayout(row_c_top)
        wrap_c_l.addLayout(row_c_bot)
        wd_cfg.addWidget(wrap_c, 2, 0, 1, 5)

        # montagem: nome do dia / data / hora — cada um pode ser ligado e movido no PVW
        self.chk_weekday_name = QCheckBox("Mostrar nome do dia")
        self.chk_weekday_name.setChecked(True)
        self.chk_weekday_name.setToolTip("Ex.: SEXTA-FEIRA — pode desligar e deixar só data/hora")
        self.chk_weekday_date = QCheckBox("Mostrar data")
        self.chk_weekday_date.setToolTip("Ex.: 13/09 ou 13 de setembro — arraste no PVW C")
        self.chk_weekday_time = QCheckBox("Mostrar horário")
        self.chk_weekday_time.setToolTip("Relógio ao vivo — arraste no PVW C independentemente")
        self.spin_weekday_date_size = QSpinBox()
        self.spin_weekday_date_size.setRange(16, 300)
        self.spin_weekday_date_size.setValue(56)
        self.spin_weekday_date_size.setPrefix("Data ")
        self.spin_weekday_date_size.setSuffix(" px")
        self.spin_weekday_date_size.setMinimumWidth(120)
        self.spin_weekday_time_size = QSpinBox()
        self.spin_weekday_time_size.setRange(16, 300)
        self.spin_weekday_time_size.setValue(64)
        self.spin_weekday_time_size.setPrefix("Hora ")
        self.spin_weekday_time_size.setSuffix(" px")
        self.spin_weekday_time_size.setMinimumWidth(120)
        self.combo_date_fmt = QComboBox()
        self.combo_date_fmt.addItem("13/09/2026", "dmy")
        self.combo_date_fmt.addItem("13/09", "dm")
        self.combo_date_fmt.addItem("13 de setembro", "long")
        wd_cfg.addWidget(self.chk_weekday_name, 3, 0, 1, 4)
        wd_cfg.addWidget(self.chk_weekday_date, 4, 0, 1, 2)
        wd_cfg.addWidget(self.chk_weekday_time, 4, 2, 1, 2)
        wd_cfg.addWidget(self.spin_weekday_date_size, 5, 0, 1, 2)
        wd_cfg.addWidget(self.spin_weekday_time_size, 5, 2, 1, 2)
        wd_cfg.addWidget(QLabel("Formato data"), 6, 0)
        wd_cfg.addWidget(self.combo_date_fmt, 6, 1, 1, 3)
        # v1.7.1: cor individual da data e do relógio (a do dia
        # é o botão "Cor do dia" da primeira linha)
        self.btn_weekday_date_color = QPushButton("Cor da data")
        self.btn_weekday_date_color.setFixedHeight(38)
        self.btn_weekday_date_color.setToolTip(
            "Escolher a cor só da DATA do Monitor C")
        self.btn_weekday_date_color.setStyleSheet(
            f"background:{self.weekday_date_color}; color:#000; "
            "font-weight:800;")
        self.btn_weekday_time_color = QPushButton("Cor do relógio")
        self.btn_weekday_time_color.setFixedHeight(38)
        self.btn_weekday_time_color.setToolTip(
            "Escolher a cor só do RELÓGIO (hora) do Monitor C")
        self.btn_weekday_time_color.setStyleSheet(
            f"background:{self.weekday_time_color}; color:#000; "
            "font-weight:800;")
        self.btn_weekday_date_color.clicked.connect(
            lambda: self._pick_weekday_part_color("date"))
        self.btn_weekday_time_color.clicked.connect(
            lambda: self._pick_weekday_part_color("time"))
        # v1.7.2: junto do "Cor do dia da semana", no topo
        self._row_cores_c.addWidget(self.btn_weekday_date_color, 1)
        self._row_cores_c.addWidget(self.btn_weekday_time_color, 1)
        wd_cfg.addWidget(self.btn_weekday_close, 8, 0, 1, 4)
        left.addLayout(wd_cfg)

        # ---- Texto livre no Painel C (igual ao texto da captura do Painel B) ----
        wd_txt_box = QFrame()
        wd_txt_box.setObjectName("weekdayTextBox")
        wd_txt_box.setStyleSheet(
            "QFrame#weekdayTextBox{background:#0E1A14; border:1px solid #2A6040;"
            " border-radius:8px;}"
        )
        wd_txt_lay = QVBoxLayout(wd_txt_box)
        wd_txt_lay.setContentsMargins(8, 6, 8, 6)
        wd_txt_lay.setSpacing(4)
        wt_top = QHBoxLayout()
        self.chk_weekday_text = QCheckBox("Texto no Painel C")
        self.chk_weekday_text.setToolTip(
            "Texto livre no MONITOR C — arraste no PVW até as bordas, como no Painel B"
        )
        self.chk_weekday_text.setStyleSheet("color:#9AE8B0; font-weight:700;")
        wt_top.addWidget(self.chk_weekday_text)
        wt_top.addStretch(1)
        wd_txt_lay.addLayout(wt_top)
        self.edit_weekday_text = QTextEdit()
        self.edit_weekday_text.setPlaceholderText("Escreva aqui… aparece no MONITOR C (dia/data/hora)")
        self.edit_weekday_text.setMaximumHeight(64)
        self.edit_weekday_text.setMinimumHeight(44)
        self.edit_weekday_text.setStyleSheet(
            "QTextEdit{background:#0A1410; color:#F0F8F4; border:1px solid #2A5040; border-radius:4px;}"
        )
        wd_txt_lay.addWidget(self.edit_weekday_text)
        wt_row = QHBoxLayout()
        self.spin_weekday_text_font = QSpinBox()
        self.spin_weekday_text_font.setRange(16, 300)
        self.spin_weekday_text_font.setValue(48)
        self.spin_weekday_text_font.setSuffix(" px")
        self.spin_weekday_text_font.setMinimumWidth(90)
        self.btn_weekday_text_color = QPushButton("Cor")
        self.btn_weekday_text_color.setStyleSheet(
            f"background:{self.weekday_text_color}; color:#111; font-weight:800; padding:4px 10px;"
        )
        self.combo_weekday_text_font = QComboBox()
        for fam in (
            "Segoe UI", "Arial", "Arial Black", "Calibri", "Consolas",
            "Georgia", "Impact", "Tahoma", "Verdana", "Comic Sans MS",
        ):
            self.combo_weekday_text_font.addItem(fam)
        self.chk_weekday_text_bold = QCheckBox("N")
        self.chk_weekday_text_bold.setChecked(True)
        self.chk_weekday_text_bold.setToolTip("Negrito")
        self.chk_weekday_text_italic = QCheckBox("I")
        self.chk_weekday_text_italic.setToolTip("Itálico")
        self.chk_weekday_text_underline = QCheckBox("S")
        self.chk_weekday_text_underline.setToolTip("Sublinhado")
        self.combo_weekday_text_align = QComboBox()
        self.combo_weekday_text_align.addItem("Centro", "center")
        self.combo_weekday_text_align.addItem("Esq.", "left")
        self.combo_weekday_text_align.addItem("Dir.", "right")
        # v1.3.1 (responsivo): duas linhas — numa só linha a fileira tinha
        # ~415 px e cortava os controles em janelas estreitas.
        wt_row.addWidget(QLabel("Tam."))
        wt_row.addWidget(self.spin_weekday_text_font)
        wt_row.addWidget(self.btn_weekday_text_color)
        wt_row.addWidget(self.combo_weekday_text_font, 1)
        wd_txt_lay.addLayout(wt_row)
        wt_row2 = QHBoxLayout()
        wt_row2.addWidget(self.chk_weekday_text_bold)
        wt_row2.addWidget(self.chk_weekday_text_italic)
        wt_row2.addWidget(self.chk_weekday_text_underline)
        wt_row2.addWidget(self.combo_weekday_text_align, 1)
        wd_txt_lay.addLayout(wt_row2)
        left.addWidget(wd_txt_box)

        # v1.7.0: fundos abstratos animados do Monitor C (estilo
        # Resolume, fundo preto, atrás da escrita, procedurais)
        bgc_box = QFrame()
        bgc_box.setObjectName("bgCAnimBox")
        bgc_box.setStyleSheet(
            "QFrame#bgCAnimBox{background:#0A1018; border:1px solid #2A4A68;"
            " border-radius:8px;}")
        bgc_lay = QVBoxLayout(bgc_box)
        bgc_lay.setContentsMargins(8, 6, 8, 6)
        bgc_lay.setSpacing(4)
        bgc_top = QHBoxLayout()
        self.chk_bg_c_anim = QCheckBox("Fundo animado abstrato (Monitor C)")
        self.chk_bg_c_anim.setToolTip(
            "12 fundos animados estilo Resolume, fundo preto e "
            "discretos, atrás do dia/data/hora/texto.\n"
            "Gerados no programa (loop longo, sem pesar): "
            "desligado, custo zero.")
        self.chk_bg_c_anim.setStyleSheet("color:#9AD0FF; font-weight:800;")
        bgc_top.addWidget(self.chk_bg_c_anim, 1)
        bgc_lay.addLayout(bgc_top)
        bgc_row = QHBoxLayout()
        bgc_row.setSpacing(4)
        self.combo_bg_c_anim = QComboBox()
        for _code, _label in BG_C_PATTERNS:
            self.combo_bg_c_anim.addItem(_label, _code)
        self.combo_bg_c_anim.setMinimumWidth(0)
        self.combo_bg_c_anim.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.combo_bg_c_anim.setToolTip("Escolher o fundo animado")
        bgc_row.addWidget(self.combo_bg_c_anim, 1)
        bgc_lay.addLayout(bgc_row)
        bgc_int = QHBoxLayout()
        bgc_int.setSpacing(4)
        bgc_int.addWidget(QLabel("Discrição"))
        self.slider_bg_c_anim = QSlider(Qt.Horizontal)
        self.slider_bg_c_anim.setRange(10, 100)
        self.slider_bg_c_anim.setValue(55)
        self.slider_bg_c_anim.setToolTip(
            "Intensidade do fundo animado — menor = mais discreto, "
            "para não atrapalhar a escrita")
        self.lbl_bg_c_anim = QLabel("55%")
        self.lbl_bg_c_anim.setFixedWidth(36)
        bgc_int.addWidget(self.slider_bg_c_anim, 1)
        bgc_int.addWidget(self.lbl_bg_c_anim)
        bgc_lay.addLayout(bgc_int)
        # v1.7.1: velocidade do movimento do fundo
        bgc_spd = QHBoxLayout()
        bgc_spd.setSpacing(4)
        bgc_spd.addWidget(QLabel("Velocidade"))
        self.slider_bg_c_anim_speed = QSlider(Qt.Horizontal)
        self.slider_bg_c_anim_speed.setRange(50, 300)
        self.slider_bg_c_anim_speed.setValue(160)
        self.slider_bg_c_anim_speed.setToolTip(
            "Velocidade do movimento do fundo animado "
            "(50% = metade, 300% = 3x mais rápido)")
        self.lbl_bg_c_anim_speed = QLabel("160%")
        self.lbl_bg_c_anim_speed.setFixedWidth(40)
        bgc_spd.addWidget(self.slider_bg_c_anim_speed, 1)
        bgc_spd.addWidget(self.lbl_bg_c_anim_speed)
        bgc_lay.addLayout(bgc_spd)
        left.addWidget(bgc_box)
        self.chk_bg_c_anim.toggled.connect(self._bg_c_anim_set_on)
        self.combo_bg_c_anim.currentIndexChanged.connect(
            self._bg_c_anim_kind_changed)
        self.slider_bg_c_anim.valueChanged.connect(
            self._bg_c_anim_intensity_changed)
        self.slider_bg_c_anim_speed.valueChanged.connect(
            self._bg_c_anim_speed_changed)

        # v1.4.0: respiro dinâmico no fim dos controles — altura calculada
        # p/ a última seção (Monitor C) conseguir alinhar no topo ao clicar
        # no PVW C; sem ele a scrollbar acabava antes e a seção ficava embaixo.
        self._controls_bottom_spacer = QWidget()
        self._controls_bottom_spacer.setFixedHeight(0)
        self._controls_bottom_spacer.setStyleSheet("background:transparent;")
        left.addWidget(self._controls_bottom_spacer)
        left.addStretch(0)

        # Splitter principal: ESQUERDA controles | DIREITA só PVWs (redimensionável com o mouse)
        pvw_host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        pvw_host.setMinimumWidth(240)
        self._splitter.addWidget(scroll)     # controles existentes, preservados
        self._splitter.addWidget(pvw_host)   # central de monitores redimensionável
        # Divisória vertical responsiva — 45% controles | 55% janelas
        self._splitter.setStretchFactor(0, 1)
        self._splitter.setStretchFactor(1, 1)
        self._splitter.setSizes([500, 500])  # 50% / 50% — lados iguais
        self._splitter.setHandleWidth(8)
        try:
            # v1.3.1: mínimos baixos para o 50/50 caber em janelas estreitas.
            scroll.setMinimumWidth(280)
            scroll.setMaximumWidth(16777215)
            pvw_host.setMinimumWidth(240)
        except Exception:
            pass
        main.addWidget(self._splitter, 1)
        # v1.4.0: clique (sem arrastar) no PVW A/B/C ou no cabeçalho do
        # monitor rola os controles até a seção correspondente.
        try:
            self._setup_pvw_click_navigation()
        except Exception as e:
            print("[pvw nav]", e)
        # v1.7.0: BLACKOUT da barra superior = blackout do
        # Monitor A; toggle_blackout sincroniza todos os botões.
        self.btn_studio_blackout.toggled.connect(self.toggle_blackout)

        # v1.3.1: no Mac o mínimo é 640 px de largura para o 50% caber
        # em telas menores (ex.: 1280 px → janela de 640 px).
        self.setMinimumSize(640 if sys.platform == "darwin" else 720, 480)
        try:
            # encaixa na área disponível do monitor
            scr = self.screen() or QGuiApplication.primaryScreen()
            if scr:
                ag = scr.availableGeometry()
                if sys.platform == "darwin":
                    # macOS (v1.3.1): o app abre maximizado (tela cheia);
                    # este tamanho é só o de reserva para quando o usuário
                    # sair do maximizado — 50% da largura e 80% da altura.
                    w = max(640, min(int(ag.width() * 0.50), ag.width() - 40))
                    h = max(480, min(int(ag.height() * 0.80), ag.height() - 40))
                else:
                    w = min(max(820, int(ag.width() * 0.72)), ag.width() - 40)
                    h = min(max(560, int(ag.height() * 0.82)), ag.height() - 40)
                self.resize(w, h)
                self.move(
                    ag.x() + (ag.width() - w) // 2,
                    ag.y() + (ag.height() - h) // 2,
                )
        except Exception:
            self.resize(900, 640)

        self.setStyleSheet("""
            QMainWindow, QWidget { background:#10151D; color:#E8EEF4; }
            QFrame#studioHeader {
                background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #171F2B,stop:0.58 #202A39,stop:1 #17212D);
                border:1px solid #35465B; border-radius:10px;
            }
            QLabel#studioBrand { color:#F2F6FC; font-size:18px; font-weight:900; letter-spacing:1px; }
            QLabel#studioSubtitle { color:#8FA8C2; font-size:10px; font-weight:700; }
            QLabel#studioClock { color:#5CF2D0; background:qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #102B32,stop:1 #071217); border:1px solid #31CDB5;
                border-top:1px solid #A1FFF0; border-bottom:2px solid #02080B;
                border-radius:7px; padding:6px 12px; font: bold 20px Consolas; min-width:105px; }
            QFrame#studioHeader QPushButton { min-height:32px; padding:4px 11px; }
            QSplitter::handle { background:#29394A; }
            QSplitter::handle:hover { background:#4B83A8; }
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #3A4A5C, stop:0.45 #2A3848, stop:1 #1A2430);
                color:#F0F4F8;
                border:1px solid #5A6A7C;
                border-top:1px solid #7A8A9C;
                border-bottom:2px solid #0A1018;
                border-radius:6px;
                padding:4px 10px;
                font-weight:700;
                min-height:24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #4A5A6C, stop:1 #2A3848);
                border-top:1px solid #9AAABC;
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #1A2430, stop:1 #2A3848);
                border-top:1px solid #0A1018;
                border-bottom:1px solid #5A6A7C;
                padding-top:5px;
                padding-bottom:3px;
            }
            QPushButton:checked {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #C04040, stop:1 #701818);
                border:1px solid #E08080;
                border-bottom:2px solid #400808;
                color:#FFFFFF;
            }
            QComboBox, QSpinBox {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #1A2430, stop:1 #0E141C);
                border:1px solid #4A5A6A;
                border-bottom:2px solid #080C10;
                border-radius:5px;
                padding:2px 4px;
                min-height:22px;
                max-height:30px;
                color:#E8EEF4;
            }
            QComboBox::drop-down { border: none; width: 18px; }
            QCheckBox {
                spacing: 8px;
                color:#E0E8F0;
                font-weight:600;
            }

            QSplitter::handle {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #2A5080, stop:0.5 #5AC8FA, stop:1 #2A5080);
                border: 1px solid #8AD8FF;
            }
            QSplitter::handle:horizontal {
                width: 8px;
                margin: 2px 0;
                border-radius: 3px;
            }
            QSplitter::handle:vertical {
                height: 8px;
                margin: 0 2px;
                border-radius: 3px;
            }
            QSplitter::handle:hover {
                background: #80E0FF;
            }
            QScrollBar:vertical {
                background: #0A1520;
                width: 18px;
                margin: 2px;
                border-radius: 8px;
                border: 1px solid #3A6080;
            }
            QScrollBar::handle:vertical {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #2A70B0, stop:0.5 #5AC8FA, stop:1 #2A70B0);
                min-height: 40px;
                border-radius: 7px;
                border: 1px solid #8AD8FF;
            }
            QScrollBar::handle:vertical:hover {
                background: #80E0FF;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: transparent;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #6A7A8A;
                border-top: 1px solid #8A9AAC;
                border-bottom: 2px solid #0A1018;
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #2A3848, stop:1 #141C28);
            }
            QCheckBox::indicator:hover {
                border: 1px solid #9AB0C8;
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #3A4860, stop:1 #1A2438);
            }
            QCheckBox::indicator:checked {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #4AD0A0, stop:1 #1A8060);
                border: 1px solid #80F0C0;
                border-bottom: 2px solid #0A4030;
                image: none;
            }
            QLabel { color:#D0D8E0; }
            QScrollArea { background: transparent; border: none; }
            QSplitter::handle {
                background: #2A3848;
                width: 5px;
                border-radius: 2px;
            }
        """)


    def _h(self, t, highlight=False, tone="purple"):
        """Faixa de seção. tone: purple | orange | green | blue."""
        lb = QLabel(t)
        lb.setAlignment(Qt.AlignCenter)
        lb.setWordWrap(True)
        lb.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        tones = {
            "purple": {
                "fg": "#F5ECFF", "b0": "#2A1848", "b1": "#7A48C8", "bd": "#C0A0FF",
            },
            "orange": {
                "fg": "#FFF0E0", "b0": "#4A2808", "b1": "#C86818", "bd": "#F0A040",
            },
            "green": {
                "fg": "#E8FFE8", "b0": "#0C3020", "b1": "#208050", "bd": "#60D090",
            },
            "blue": {
                "fg": "#E8F4FF", "b0": "#102838", "b1": "#2870A8", "bd": "#70C0F0",
            },
        }
        tc = tones.get(tone, tones["purple"])
        fs = "13px" if highlight else "12px"
        pad = "8px 10px" if highlight else "6px 8px"
        lb.setStyleSheet(
            f"color:{tc['fg']}; font-weight:900; font-size:{fs}; margin-top:6px;"
            f"background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"  stop:0 {tc['b0']}, stop:0.5 {tc['b1']}, stop:1 {tc['b0']});"
            f"border:2px solid {tc['bd']}; border-radius:7px; padding:{pad};"
        )
        # sem maximumHeight — evita cortar o texto da faixa
        lb.setMinimumHeight(30)
        return lb



    # ===== v1.4.0: clique no PVW rola os controles até a seção =====
    # Escolha p/ não conflitar com arrastar: a rolagem dispara só no
    # clique SEM arrasto (pressionar e soltar com movimento <= 6 px).
    # Arrastar texto/elemento/câmera continua igual e NÃO rola os
    # controles no meio da operação. O filtro nunca consome o evento,
    # então play/pause do PVW captura, dígitos clicáveis e scroll de
    # tamanho seguem funcionando como antes.
    _PVW_NAV_LABELS = {
        "a": "Monitor A · cronômetro / relógio / aviso",
        "b": "Monitor B · captura / câmera",
        "c": "Monitor C · dia / data / hora",
    }

    def _setup_pvw_click_navigation(self):
        self._pvw_nav_targets = {}   # id(widget) -> "a"|"b"|"c"
        self._pvw_nav_press = None   # (id(widget), QPoint, arrastou?)
        self._pvw_nav_anim = None
        self._pvw_nav_highlight_token = 0
        panes = getattr(self, "_pvw_panes", {}) or {}
        for key, (_pane, header, widget) in panes.items():
            for w in (widget, header):
                self._pvw_nav_targets[id(w)] = key
                w.installEventFilter(self)
            header.setCursor(Qt.PointingHandCursor)
            header.setToolTip(
                "Clique: os controles da esquerda rolam até a seção "
                f"deste monitor ({self._PVW_NAV_LABELS.get(key, key)})"
            )
            tip = widget.toolTip() or ""
            extra = "Clique sem arrastar = ir aos controles deste monitor"
            if extra not in tip:
                widget.setToolTip((tip + "\n" + extra).strip())
        # respiro do fim dos controles acompanha o tamanho da janela
        try:
            self._controls_scroll.viewport().installEventFilter(self)
        except Exception:
            pass
        QTimer.singleShot(0, self._update_controls_bottom_spacer)

    def _pvw_section_anchor(self, key):
        """Widget que marca o início da seção de controles do monitor."""
        if key == "b":
            return getattr(self, "_section_b_header", None)
        if key == "c":
            return getattr(self, "_section_c_header", None)
        return getattr(self, "lbl_logo", None)  # A = topo dos controles

    def _update_controls_bottom_spacer(self):
        """Altura do respiro final p/ a seção C alinhar no topo."""
        try:
            scroll = self._controls_scroll
            host = self._controls_host
            spacer = self._controls_bottom_spacer
            anchor = self._pvw_section_anchor("c")
            if anchor is None:
                return
            viewport_h = scroll.viewport().height()
            if viewport_h <= 0 or host.height() <= 0:
                return
            anchor_y = anchor.mapTo(host, QPoint(0, 0)).y()
            # conteúdo real depois do início da seção C (sem o respiro)
            tail_h = host.height() - spacer.height() - anchor_y
            want = max(0, min(viewport_h, viewport_h - tail_h))
            if abs(want - spacer.height()) > 2:
                spacer.setFixedHeight(int(want))
        except Exception:
            pass

    def _scroll_controls_to_section(self, key, animate=True):
        """Rola os controles até a seção do monitor, alinhada no topo."""
        try:
            scroll = self._controls_scroll
            host = self._controls_host
            anchor = self._pvw_section_anchor(key)
            if anchor is None:
                return False
            self._update_controls_bottom_spacer()
            # garante geometria atualizada antes de medir a âncora
            if host.layout() is not None:
                host.layout().activate()
            bar = scroll.verticalScrollBar()
            anchor_y = anchor.mapTo(host, QPoint(0, 0)).y()
            # margem do layout da coluna (4 px) — seção encostada no topo
            target = max(bar.minimum(), min(bar.maximum(), anchor_y - 4))
            if self._pvw_nav_anim is not None:
                self._pvw_nav_anim.stop()
                self._pvw_nav_anim = None
            if animate and abs(bar.value() - target) > 4:
                anim = QPropertyAnimation(bar, b"value", self)
                anim.setDuration(350)
                anim.setStartValue(bar.value())
                anim.setEndValue(int(target))
                anim.setEasingCurve(QEasingCurve.OutCubic)
                self._pvw_nav_anim = anim
                anim.start()
            else:
                bar.setValue(int(target))
            self._highlight_pvw_section(key)
            try:
                self.statusBar().showMessage(
                    f"Controles: {self._PVW_NAV_LABELS.get(key, key)}", 1800)
            except Exception:
                pass
            return True
        except Exception as e:
            print("[pvw nav scroll]", e)
            return False

    def _highlight_pvw_section(self, key):
        """Destaque temporário (~1,5 s) na seção e no cabeçalho do monitor."""
        # restaura já o destaque anterior (cliques seguidos não acumulam)
        for w, orig in getattr(self, "_pvw_nav_highlight_saved", []):
            try:
                w.setStyleSheet(orig)
            except Exception:
                pass
        self._pvw_nav_highlight_token += 1
        token = self._pvw_nav_highlight_token
        targets = []
        anchor = self._pvw_section_anchor(key)
        if anchor is not None:
            targets.append(anchor)
        panes = getattr(self, "_pvw_panes", {}) or {}
        if key in panes:
            targets.append(panes[key][1])  # cabeçalho do monitor
        saved = []
        for w in targets:
            orig = w.styleSheet()
            saved.append((w, orig))
            # borda dourada grossa por cima do estilo atual (tema intacto)
            w.setStyleSheet(
                orig + "\nborder:3px solid #FFD23F; border-radius:8px;")
        self._pvw_nav_highlight_saved = saved
        self._pvw_nav_highlighted = [w for w, _o in saved]

        def _restore():
            if token != self._pvw_nav_highlight_token:
                return  # outro clique assumiu o destaque
            for w, orig in saved:
                try:
                    w.setStyleSheet(orig)
                except Exception:
                    pass
            self._pvw_nav_highlight_saved = []
            self._pvw_nav_highlighted = []

        QTimer.singleShot(1500, _restore)

    def eventFilter(self, obj, event):
        try:
            et = event.type()
            # janela redimensionou: recalcula o respiro dos controles
            scroll = getattr(self, "_controls_scroll", None)
            if (scroll is not None and obj is scroll.viewport()
                    and et == QEvent.Resize):
                QTimer.singleShot(0, self._update_controls_bottom_spacer)
                return False
            targets = getattr(self, "_pvw_nav_targets", None)
            if not targets or id(obj) not in targets:
                return False
            if et == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
                self._pvw_nav_press = (id(obj), event.position().toPoint(), False)
            elif et == QEvent.MouseMove and self._pvw_nav_press is not None:
                wid, pos, _dragged = self._pvw_nav_press
                if wid == id(obj):
                    p = event.position().toPoint()
                    if abs(p.x() - pos.x()) + abs(p.y() - pos.y()) > 6:
                        self._pvw_nav_press = (wid, pos, True)
            elif et == QEvent.MouseButtonRelease and event.button() == Qt.LeftButton:
                press = self._pvw_nav_press
                self._pvw_nav_press = None
                if press is not None and press[0] == id(obj) and not press[2]:
                    p = event.position().toPoint()
                    if abs(p.x() - press[1].x()) + abs(p.y() - press[1].y()) <= 6:
                        self._scroll_controls_to_section(targets[id(obj)])
        except Exception:
            pass
        return False  # nunca consome: arrastar/play/scroll seguem iguais

    def _refill_cap_monitors(self):
        try:
            combo = getattr(self, "combo_cap_mon", None)
            if combo is None:
                return
            cur = combo.currentData()
            explicit = bool(combo.property("_user_picked"))
            combo.blockSignals(True)
            combo.clear()
            screens = QGuiApplication.screens() or []
            panel = self._moderator_screen_index()
            combo.addItem("Todos (exceto painel)", "all")
            for i, s in enumerate(screens):
                try:
                    g = s.geometry()
                    tag = " · painel" if i == panel else " · telão"
                    label = f"{i+1}: {s.name()} {g.width()}x{g.height()}{tag}"
                except Exception:
                    label = f"Monitor {i+1}"
                combo.addItem(label, i)
            # Padrão/restaurado degenerado nunca aponta para o painel
            # havendo tela externa (v1.3.8: era a tela preta no Mac).
            idxs, _redir, _cov = resolve_output_indices(
                cur, panel, len(screens), explicit=explicit)
            want = cur if cur == "all" else (idxs[0] if idxs else cur)
            for j in range(combo.count()):
                if combo.itemData(j) == want:
                    combo.setCurrentIndex(j)
                    break
            combo.blockSignals(False)
        except Exception as e:
            print("[cap mon]", e)

    def _refill_monitors(self):
        try:
            self._refill_cap_monitors()
        except Exception:
            pass
        screens = QGuiApplication.screens()
        combos = (
            self.combo_crono_mon, self.combo_clock_mon, self.combo_both_mon,
            getattr(self, "combo_weekday_mon", None),
        )
        combos = tuple(c for c in combos if c is not None)
        panel = self._moderator_screen_index()
        for cb in combos:
            cur = cb.currentData()
            explicit = bool(cb.property("_user_picked"))
            cb.blockSignals(True)
            cb.clear()
            for i, s in enumerate(screens):
                try:
                    g = s.geometry()
                    name = ""
                    try:
                        name = s.name() or ""
                    except Exception:
                        name = ""
                    tag = " · painel" if i == panel else " · telão"
                    label = f"M{i+1} {g.width()}×{g.height()}{tag}"
                    if name:
                        label = f"M{i+1}: {name} {g.width()}×{g.height()}{tag}"
                except Exception:
                    label = f"Monitor {i+1}"
                cb.addItem(label, i)
            cb.addItem("Todos (exceto painel)", "all")
            # Restaura a escolha; padrão antigo no painel (índice 0) sem
            # escolha explícita migra para a primeira tela externa.
            idxs, _redir, _cov = resolve_output_indices(
                cur, panel, len(screens), explicit=explicit)
            want = cur if cur == "all" else (idxs[0] if idxs else cur)
            for i in range(cb.count()):
                if cb.itemData(i) == want:
                    cb.setCurrentIndex(i)
                    break
            cb.blockSignals(False)

    def _wire(self):
        self.btn_play.clicked.connect(self.start)
        self.btn_pause.clicked.connect(self.pause)
        self.btn_reset.clicked.connect(self.reset)
        self.btn_apply_time.clicked.connect(self.apply_preset_time)
        self.chk_crono.toggled.connect(self._flags)
        self.chk_clock.toggled.connect(self._flags)
        self.chk_countdown.toggled.connect(self._flags)
        self.spin_font_crono.valueChanged.connect(self._fonts)
        self.spin_font_clock.valueChanged.connect(self._fonts)
        self.btn_color_crono.clicked.connect(lambda: self.cycle_color("crono"))
        try:
            self.btn_bg_color_a.clicked.connect(lambda: self.pick_bg_panel("a"))
            self.btn_bg_pick_a.clicked.connect(lambda: self.pick_bg_panel("a"))
            self.btn_bg_color_a2.clicked.connect(lambda: self.pick_bg_panel("a2"))
            self.btn_bg_pick_a2.clicked.connect(lambda: self.pick_bg_panel("a2"))
            self.chk_bg_dual_a.toggled.connect(self._bg_dual_a_toggled)
            self.spin_bg_split_a.valueChanged.connect(self._bg_split_a_changed)
            self.btn_bg_color_c.clicked.connect(lambda: self.pick_bg_panel("c"))
            self.btn_bg_pick_c.clicked.connect(lambda: self.pick_bg_panel("c"))
            self.btn_bg_color_c2.clicked.connect(lambda: self.pick_bg_panel("c2"))
            self.btn_bg_pick_c2.clicked.connect(lambda: self.pick_bg_panel("c2"))
            self.chk_bg_dual_c.toggled.connect(self._bg_dual_c_toggled)
            self.spin_bg_split_c.valueChanged.connect(self._bg_split_c_changed)
            self.btn_bg_image_c.clicked.connect(self.pick_bg_image_c)
            self.btn_bg_clear_c.clicked.connect(self.clear_bg_image_c)
        except Exception as e:
            print("[wire bg panels]", e)
        try:
            self.btn_save_setup.clicked.connect(self.save_setup_dialog)
            self.btn_load_setup.clicked.connect(self.load_setup_dialog)
        except Exception as e:
            print("[wire setup]", e)
        self.btn_color_clock.clicked.connect(lambda: self.cycle_color("clock"))
        self.btn_pick_crono.clicked.connect(lambda: self.pick_color("crono"))
        self.btn_pick_clock.clicked.connect(lambda: self.pick_color("clock"))
        self.btn_center.clicked.connect(self.center_texts)
        try:
            self.combo_lang.currentIndexChanged.connect(self._on_lang_changed)
            self.btn_about.clicked.connect(self.mostrar_autor)
        except Exception:
            pass
        self.btn_proj_crono.clicked.connect(lambda: self.project("crono"))
        self.btn_proj_clock.clicked.connect(lambda: self.project("clock"))
        self.btn_proj_both.clicked.connect(lambda: self.project("both"))
        self.btn_refresh_mon.clicked.connect(self._refill_monitors)
        try:
            self.combo_output_fill.currentIndexChanged.connect(self._on_output_fill_changed)
        except Exception:
            pass
        for _bb in (self.btn_blackout, self.btn_blackout_crono,
                    self.btn_blackout_clock):
            _bb.toggled.connect(self.toggle_blackout)
        self.btn_close.clicked.connect(self.close_all_outputs)
        for cb in (
            getattr(self, "combo_crono_mon", None),
            getattr(self, "combo_clock_mon", None),
            getattr(self, "combo_both_mon", None),
            getattr(self, "combo_weekday_mon", None),
            getattr(self, "combo_cap_mon", None),
        ):
            if cb is not None:
                cb.currentIndexChanged.connect(self._refresh_pvw_guides)
                # activated só dispara por ação do operador: marca a
                # escolha como explícita (pode mirar o painel, com aviso).
                cb.activated.connect(
                    lambda _i, c=cb: c.setProperty("_user_picked", True))
        self.chk_expired.toggled.connect(self._on_expired_option)
        self.btn_show_expired.clicked.connect(self.force_expired_screen)
        self.btn_aviso.clicked.connect(self.toggle_aviso)
        self.btn_clear_expired.clicked.connect(self.clear_expired_screen)
        try:
            self.edit_aviso.textChanged.connect(self._aviso_live_text)
            self.combo_aviso_lang.currentIndexChanged.connect(self._on_aviso_lang_changed)
            try:
                self.combo_cap_lang.currentIndexChanged.connect(self._on_cap_lang_changed)
            except Exception:
                pass
            try:
                self.btn_cap_save.clicked.connect(self._cap_save_preset)
                self.btn_cap_load.clicked.connect(self._cap_load_preset)
                self.btn_cap_del.clicked.connect(self._cap_del_preset)
            except Exception as e:
                print("[cap presets wire]", e)
            self.spin_aviso_font.valueChanged.connect(self._aviso_live_font)
            self.btn_aviso_color.clicked.connect(self._aviso_pick_color)
            self.btn_aviso_telao.clicked.connect(self._aviso_send_telao)
            self.btn_aviso_hide.clicked.connect(self._aviso_hide)
            self.btn_aviso_save.clicked.connect(self._aviso_save_preset)
            self.btn_aviso_load.clicked.connect(self._aviso_load_preset)
            self.btn_aviso_del.clicked.connect(self._aviso_del_preset)
            QTimer.singleShot(400, self._aviso_load_presets_file)
            QTimer.singleShot(450, self._load_text_memories)
            QTimer.singleShot(500, self._cap_load_presets_file)
        except Exception as e:
            print("[wire aviso]", e)
        # calendário
        # dia da semana
        self.btn_proj_weekday.clicked.connect(self.project_weekday)
        self.btn_weekday_close.clicked.connect(self.close_weekday)
        self.btn_weekday_blackout.toggled.connect(self.toggle_weekday_blackout)
        # v1.7.2: os 3 botões de cor abrem a paleta do mesmo
        # jeito; o "…" gira cores prontas do dia
        self.btn_weekday_color.clicked.connect(
            lambda: self._pick_weekday_part_color("day"))
        self.btn_weekday_pick.clicked.connect(self.cycle_weekday_color)
        self.spin_weekday_size.valueChanged.connect(self._weekday_style)
        self.combo_weekday_font.currentTextChanged.connect(self._weekday_style)
        self.chk_weekday_bold.toggled.connect(self._weekday_style)
        self.chk_weekday_italic.toggled.connect(self._weekday_style)
        self.chk_weekday_name.toggled.connect(self._weekday_compose)
        self.chk_weekday_date.toggled.connect(self._weekday_compose)
        self.chk_weekday_time.toggled.connect(self._weekday_compose)
        self.spin_weekday_date_size.valueChanged.connect(self._weekday_compose)
        self.spin_weekday_time_size.valueChanged.connect(self._weekday_compose)
        self.combo_date_fmt.currentIndexChanged.connect(self._weekday_compose)
        # Texto livre Painel C (paridade com texto da captura / Painel B)
        try:
            self.chk_weekday_text.toggled.connect(self._weekday_text_toggled)
            self.edit_weekday_text.textChanged.connect(self._weekday_text_changed)
            self.spin_weekday_text_font.valueChanged.connect(self._weekday_text_font_changed)
            self.btn_weekday_text_color.clicked.connect(self._weekday_text_pick_color)
            self.combo_weekday_text_font.currentTextChanged.connect(self._weekday_text_style_changed)
            self.chk_weekday_text_bold.toggled.connect(self._weekday_text_style_changed)
            self.chk_weekday_text_italic.toggled.connect(self._weekday_text_style_changed)
            self.chk_weekday_text_underline.toggled.connect(self._weekday_text_style_changed)
            self.combo_weekday_text_align.currentIndexChanged.connect(self._weekday_text_style_changed)
        except Exception as e:
            print("[wire weekday text]", e)

        # captura 1080p
        try:
            self.btn_cam_start.clicked.connect(self.capture_start_camera)
            # Ao escolher a câmera na lista, a captura começa sozinha e
            # aparece no Monitor B (sem precisar clicar em "▶ Câmera").
            # "activated" só dispara na escolha do usuário, não nas
            # recargas automáticas da lista (hot-plug).
            self.combo_cam.activated.connect(
                lambda _i: self.capture_start_camera()
            )
            self.btn_cam_stop.clicked.connect(self.capture_stop_camera)
            self.btn_cap_image.clicked.connect(self.capture_load_image)
            self.btn_cap_video_over.clicked.connect(self.capture_load_media2)
            try:
                self.btn_vidq_add.clicked.connect(self._vidq_add)
                self.btn_vidq_prev.clicked.connect(lambda: self._vidq_step(-1))
                self.btn_vidq_next.clicked.connect(lambda: self._vidq_step(1))
                self.btn_vidq_play.clicked.connect(self._vidq_play)
                self.btn_vidq_pause.clicked.connect(self._vidq_pause)
                self.btn_vidq_stop.clicked.connect(self._vidq_stop)
                self.btn_vidq_clear.clicked.connect(self._vidq_clear)
                self.combo_vidq_mode.currentIndexChanged.connect(self._vidq_mode_changed)
            except Exception as e:
                print("[vidq wire]", e)
            self.btn_cap_clear_img.clicked.connect(self.capture_clear_menu)
            self.btn_cap_bg.clicked.connect(self.capture_pick_bg)
            self.btn_cap_slides.clicked.connect(self.capture_load_slideshow)
            self.btn_slide_play.toggled.connect(self._toggle_slideshow)
            self.combo_slide_sec.currentIndexChanged.connect(self._on_slide_interval)
            self.combo_slide_fade.currentIndexChanged.connect(self._on_slide_fade_speed)
            # texto cronômetro: só painel esquerdo (aviso) — sem linha duplicada à direita
            self.chk_footer_cap.toggled.connect(self._footer_cap_toggled)
            self.edit_footer_cap.textChanged.connect(self._footer_cap_text_changed)
            self.spin_footer_cap_font.valueChanged.connect(self._footer_cap_font_changed)
            self.btn_footer_cap_color.clicked.connect(self._footer_cap_pick_color)
            self.combo_footer_cap_font.currentTextChanged.connect(self._footer_cap_style_changed)
            self.chk_footer_cap_bold.toggled.connect(self._footer_cap_style_changed)
            self.chk_footer_cap_italic.toggled.connect(self._footer_cap_style_changed)
            self.chk_footer_cap_underline.toggled.connect(self._footer_cap_style_changed)
            self.combo_footer_cap_align.currentIndexChanged.connect(self._footer_cap_style_changed)
            self.chk_bg_loop.toggled.connect(self._on_bg_loop_toggled)
            try:
                self.slider_cap_vol.valueChanged.connect(self._on_cap_volume)
                self.btn_cap_mute.toggled.connect(self._on_cap_mute)
            except Exception:
                pass
            try:
                if getattr(self, "_cap_end_timer", None) is None:
                    self._cap_end_timer = QTimer(self)
                    self._cap_end_timer.setInterval(200)
                    self._cap_end_timer.timeout.connect(self._cap_video1_end_poll)
                self._cap_end_timer.start()
            except Exception:
                pass
            try:
                if getattr(self, "_vu_timer", None) is None:
                    self._vu_timer = QTimer(self)
                    self._vu_timer.setInterval(80)
                    self._vu_timer.timeout.connect(self._tick_vu)
                self._vu_timer.start()
            except Exception:
                pass
            try:
                self.combo_cap_fill.currentIndexChanged.connect(self._on_cap_fill_changed)
            except Exception as e:
                print("[wire cap_fill]", e)
            try:
                self.combo_cam_shape.currentIndexChanged.connect(self._cam_shape_changed)
                self.combo_vid2_shape.currentIndexChanged.connect(self._vid2_shape_changed)
            except Exception as e:
                print("[wire cam_shape]", e)
            try:
                self.chk_cap_overlay_crono.toggled.connect(self._cap_overlay_flags)
                self.chk_cap_overlay_clock.toggled.connect(self._cap_overlay_flags)
            except Exception as e:
                print("[wire overlay_flags]", e)
            # cronômetro da captura (cada connect isolado)
            try:
                self.btn_cap_play.toggled.connect(self._toggle_cap_play)
                try:
                    self.atualizar_texto_cronometro_cap()
                except Exception:
                    pass
            except Exception as e:
                print("[wire btn_cap_play]", e)
            try:
                self.spin_cap_min.valueChanged.connect(lambda *_: None)
                self.spin_cap_sec.valueChanged.connect(lambda *_: None)
            except Exception:
                pass
            try:
                self.btn_color_crono_cap.clicked.connect(lambda: self._pick_color_cap("crono"))
                self.btn_color_clock_cap.clicked.connect(lambda: self._pick_color_cap("clock"))
            except Exception as e:
                print("[wire color_cap]", e)
            try:
                self.btn_cap_zoom_in.clicked.connect(lambda: self._cap_zoom(1))
                self.btn_cap_zoom_out.clicked.connect(lambda: self._cap_zoom(-1))
                self.btn_cap_reset_media.clicked.connect(self._cap_reset_media)
                self.slider_cam_size.valueChanged.connect(self._on_cam_size_slider)
                self.btn_cam_pip.clicked.connect(self._cam_preset_pip)
            except Exception as e:
                print("[wire cam_cap]", e)
            try:
                self.btn_proj_cap.clicked.connect(self.project_capture)
                self.btn_cap_blackout.toggled.connect(self.toggle_cap_blackout)
                self.btn_close_cap.clicked.connect(self.close_capture_outputs)
            except Exception as e:
                print("[wire proj_cap]", e)
            try:
                QTimer.singleShot(300, self._refill_cameras)
                QTimer.singleShot(350, self._refill_audio_inputs)
            except Exception:
                pass
            try:
                self.combo_cap_audio.currentIndexChanged.connect(
                    lambda *_: self._attach_capture_audio_input()
                    if getattr(self.capture, "camera_on", False) else None
                )
            except Exception:
                pass
            # hot-plug: reconhece HDMI/USB sem reiniciar o programa
            try:
                if getattr(self, "_device_watch_timer", None) is None:
                    self._device_watch_timer = QTimer(self)
                    self._device_watch_timer.setInterval(2000)
                    self._device_watch_timer.timeout.connect(self._watch_capture_devices)
                    self._device_watch_timer.start()
            except Exception as e:
                print("[wire device watch]", e)
        except Exception as e:
            print("[wire capture]", e)

        # Botões → Telão: roxo translúcido fixo (verde só quando acionado)
        try:
            self._apply_all_proj_btn_idle()
        except Exception:
            pass
        # sincroniza flags do dia da semana com os checkboxes
        try:
            QTimer.singleShot(200, self._weekday_compose)
        except Exception:
            pass

    def _watch_capture_devices(self):
        """Detecta conexão/desconexão física de câmeras e áudios (HDMI/USB)."""
        try:
            if not QT_CAMERA_OK or QMediaDevices is None:
                return
            vids = list(QMediaDevices.videoInputs() or [])
            sig = tuple(
                (getattr(d, "id", lambda: b"")() if callable(getattr(d, "id", None)) else str(getattr(d, "description", lambda: "")()))
                for d in vids
            )
            # fallback estável por descrição
            try:
                sig = tuple((d.description() or f"cam{i}") for i, d in enumerate(vids))
            except Exception:
                pass
            prev = getattr(self, "_cam_device_sig", None)
            if prev is None:
                self._cam_device_sig = sig
            elif sig != prev:
                self._cam_device_sig = sig
                cur_text = ""
                try:
                    cur_text = self.combo_cam.currentText()
                except Exception:
                    pass
                self._refill_cameras()
                # tenta manter a mesma câmera selecionada
                try:
                    for i in range(self.combo_cam.count()):
                        if self.combo_cam.itemText(i) == cur_text:
                            self.combo_cam.setCurrentIndex(i)
                            break
                except Exception:
                    pass
                try:
                    n = len(vids)
                    self._set_pvw_status(
                        f"Dispositivos de captura atualizados · {n} câmera(s)"
                    )
                except Exception:
                    pass
            # lista de áudio (para mute/volume de entrada se disponível)
            try:
                auds = list(QMediaDevices.audioInputs() or [])
                asig = tuple((a.description() or f"mic{i}") for i, a in enumerate(auds))
                aprev = getattr(self, "_audio_device_sig", None)
                if aprev is None:
                    self._audio_device_sig = asig
                elif asig != aprev:
                    self._audio_device_sig = asig
                    self._refill_audio_inputs()
            except Exception:
                pass
            # monitores externos (HDMI/DisplayPort) — atualiza combos de projeção
            try:
                screens = QGuiApplication.screens() or []
                msig = tuple(
                    f"{s.name()}|{s.geometry().width()}x{s.geometry().height()}"
                    for s in screens
                )
                mprev = getattr(self, "_monitor_sig", None)
                if mprev is None:
                    self._monitor_sig = msig
                elif msig != mprev:
                    self._monitor_sig = msig
                    self._refill_monitors()
                    try:
                        self._set_pvw_status(
                            f"Monitores atualizados · {len(screens)} tela(s)"
                        )
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception as e:
            print("[device watch]", e)

    def _refill_audio_inputs(self):
        """Atualiza combo de entrada de áudio (se existir na UI)."""
        combo = getattr(self, "combo_cap_audio", None)
        if combo is None:
            return
        try:
            cur = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            combo.addItem("Sem áudio de câmera", None)
            if QT_CAMERA_OK and QMediaDevices is not None:
                for i, dev in enumerate(list(QMediaDevices.audioInputs() or [])):
                    name = dev.description() or f"Áudio {i+1}"
                    combo.addItem(name, i)
            # restaura seleção
            if cur is not None:
                for i in range(combo.count()):
                    if combo.itemData(i) == cur:
                        combo.setCurrentIndex(i)
                        break
            combo.blockSignals(False)
        except Exception as e:
            print("[audio list]", e)
            try:
                combo.blockSignals(False)
            except Exception:
                pass

    def _effective_crono_color(self):
        """Cor do regressivo: amarelo ≤20 min, vermelho ≤10 min (só em countdown)."""
        base = getattr(self, "_user_color_crono", None) or self.color_crono
        if not getattr(self, "_auto_warn_color", True):
            return base
        if not getattr(self, "count_down", False):
            return base
        sec = max(0, int(self.total_seconds))
        if sec <= 600:  # 10 min
            return "#FF2222"
        if sec <= 1200:  # 20 min
            return "#FFD600"
        return base

    def atualizar_texto_cronometro(self):
        sec = max(0, int(self.total_seconds))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        try:
            if h > 0:
                # modo horas: [HH]h : [MM]  (segundos continuam no total; dígitos = hora + min)
                hh = min(99, int(h))
                self.dig_min_dez.setText(str(hh // 10))
                self.dig_min_uni.setText(str(hh % 10))
                self.dig_seg_dez.setText(str(m // 10))
                self.dig_seg_uni.setText(str(m % 10))
                # pesos: hora e minuto
                self.dig_min_dez.peso = 36000
                self.dig_min_uni.peso = 3600
                self.dig_seg_dez.peso = 600
                self.dig_seg_uni.peso = 60
                if hasattr(self, "lbl_hour_h") and self.lbl_hour_h is not None:
                    self.lbl_hour_h.show()
                    self.lbl_hour_h.setStyleSheet(
                        f"color:{self._effective_crono_color()}; font: bold 15px 'Segoe UI';"
                        " background:transparent; border:none; padding:0 0 6px 0;"
                    )
            else:
                # modo MM:SS
                mm = min(99, int(m))
                self.dig_min_dez.setText(str(mm // 10))
                self.dig_min_uni.setText(str(mm % 10))
                self.dig_seg_dez.setText(str(s // 10))
                self.dig_seg_uni.setText(str(s % 10))
                self.dig_min_dez.peso = 600
                self.dig_min_uni.peso = 60
                self.dig_seg_dez.peso = 10
                self.dig_seg_uni.peso = 1
                if hasattr(self, "lbl_hour_h") and self.lbl_hour_h is not None:
                    self.lbl_hour_h.hide()
            col = self._effective_crono_color()
            self.color_crono = col  # usado no paint / telão
            for d in (self.dig_min_dez, self.dig_min_uni, self.dig_seg_dez, self.dig_seg_uni):
                try:
                    d.setDigitColor(col)
                except Exception:
                    pass
            try:
                if hasattr(self, "_sep_colon") and self._sep_colon is not None:
                    self._sep_colon.setStyleSheet(
                        f"color:{col}; font-family:Consolas,'Courier New'; font-size:77px; font-weight:900;"
                    )
            except Exception:
                pass
        except Exception:
            pass
        try:
            self.preview.update()
        except Exception:
            pass

    def apply_preset_time(self):
        self.total_seconds = int(self.spin_min.value()) * 60 + int(self.spin_sec.value())
        self.atualizar_texto_cronometro()
        self.refresh_outputs()
        try:
            if getattr(self, "weekday_show_time", False) or self.weekday_outputs:
                self._update_weekday_preview_label()
                for w in self.weekday_outputs.values():
                    w.update()
        except Exception:
            pass

    def start(self):
        self.running = True
        self.btn_play.setStyleSheet("background:#d83b01; color:white; font-weight:700;")

    def pause(self):
        self.running = False
        self.btn_play.setStyleSheet("")

    def reset(self):
        self.running = False
        self.btn_play.setStyleSheet("")
        self.clear_expired_screen()
        if self.count_down:
            self.total_seconds = int(self.spin_min.value()) * 60 + int(self.spin_sec.value())
        else:
            self.total_seconds = 0
        self.atualizar_texto_cronometro()
        self.refresh_outputs()

    def toggle_play(self):
        if self.running:
            self.pause()
        else:
            self.start()

    def _on_tick(self):
        if self.running:
            if self.count_down:
                if self.total_seconds > 0:
                    self.total_seconds = max(0, self.total_seconds - 0.2)
                    if self.total_seconds <= 0:
                        self.total_seconds = 0
                        self.running = False
                        self.btn_play.setStyleSheet("")
                        if self.auto_expired_screen:
                            self.force_expired_screen()
                else:
                    self.running = False
                    self.btn_play.setStyleSheet("")
            else:
                self.total_seconds += 0.2
        # tempo excedente crescente após esgotar (cronômetro principal)
        if getattr(self, "expired_active", False) and getattr(self, "overtime_running", False):
            self.overtime_seconds = float(getattr(self, "overtime_seconds", 0.0) or 0.0) + 0.2
        self.atualizar_texto_cronometro()
        self.refresh_outputs()

        # cronômetro independente do overlay da captura
        if getattr(self, "running_cap", False):
            # count_down_cap mantido internamente (UI sem checkbox)
            if getattr(self, "count_down_cap", False):
                if float(self.total_seconds_cap) > 0:
                    self.total_seconds_cap = max(0.0, float(self.total_seconds_cap) - 0.2)
                    if self.total_seconds_cap <= 0:
                        self.total_seconds_cap = 0
                        self.running_cap = False
                        try:
                            self.btn_cap_play.blockSignals(True)
                            self.btn_cap_play.setChecked(False)
                            self.btn_cap_play.setText("▶")
                            self.btn_cap_play.blockSignals(False)
                        except Exception:
                            pass
                        if getattr(self, "auto_expired_cap", True):
                            self.expired_cap_active = True
                            self.overtime_seconds_cap = 0.0
                            self.overtime_running_cap = True
                else:
                    # regressivo com 0: não fica “rodando” em vão
                    self.running_cap = False
                    try:
                        self.btn_cap_play.blockSignals(True)
                        self.btn_cap_play.setChecked(False)
                        self.btn_cap_play.setText("▶")
                        self.btn_cap_play.blockSignals(False)
                    except Exception:
                        pass
            else:
                self.total_seconds_cap = min(359999.0, float(self.total_seconds_cap) + 0.2)
            # atualiza dígitos + repinta overlay da captura enquanto crono roda
            try:
                self.atualizar_texto_cronometro_cap()
            except Exception:
                pass
            try:
                self.preview_capture.update()
                for w in list(getattr(self, "capture_outputs", {}).values()):
                    w.update()
            except Exception:
                pass
        if getattr(self, "expired_cap_active", False) and getattr(self, "overtime_running_cap", False):
            self.overtime_seconds_cap = float(getattr(self, "overtime_seconds_cap", 0.0) or 0.0) + 0.2
            try:
                self.preview_capture.update()
                for w in list(getattr(self, "capture_outputs", {}).values()):
                    w.update()
            except Exception:
                pass

    def _flags(self, *_):
        self.show_crono = self.chk_crono.isChecked()
        self.show_clock = self.chk_clock.isChecked()
        self.count_down = self.chk_countdown.isChecked()
        self.refresh_outputs()
        self.preview.update()



    def _fonts(self, *_):
        self.font_crono = int(self.spin_font_crono.value())
        self.font_clock = int(self.spin_font_clock.value())
        nx, ny = clamp_norm_pos(self.crono_text(), self.font_crono, *self.pos_crono)
        self.pos_crono = (nx, ny)
        nx, ny = clamp_norm_pos(self.clock_text(), self.font_clock, *self.pos_clock)
        self.pos_clock = (nx, ny)
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass
        try:
            self.preview_capture.update()
        except Exception:
            pass

    def cycle_color(self, which):
        if which == "crono":
            self._color_idx_crono = (self._color_idx_crono + 1) % len(self.COLORS)
            self.color_crono = self.COLORS[self._color_idx_crono]
            self._user_color_crono = self.color_crono
            self.btn_color_crono.setStyleSheet(
                f"background:{self._user_color_crono}; color:#000; font-weight:700;"
            )
        else:
            self._color_idx_clock = (self._color_idx_clock + 1) % len(self.COLORS)
            self.color_clock = self.COLORS[self._color_idx_clock]
            try:
                self.btn_color_clock.setStyleSheet(
                    f"background:{self.color_clock}; color:#000; font-weight:700;"
                )
            except Exception:
                pass
        self.refresh_outputs()
        try:
            self.preview.update()
            self.preview_capture.update()
        except Exception:
            pass

    def pick_color(self, which):
        initial = self.color_crono if which == "crono" else self.color_clock
        col = QColorDialog.getColor(QColor(initial), self, "Cor")
        if not col.isValid():
            return
        hx = col.name()
        if which == "crono":
            self.color_crono = hx
            self._user_color_crono = hx
            self.btn_color_crono.setStyleSheet(f"background:{hx}; color:#000; font-weight:700;")
        else:
            self.color_clock = hx
            try:
                self.btn_color_clock.setStyleSheet(f"background:{hx}; color:#000; font-weight:700;")
            except Exception:
                pass
        self.refresh_outputs()
        try:
            self.preview.update()
            self.preview_capture.update()
        except Exception:
            pass

    def pick_bg_image_c(self):
        """Imagem de fundo do MONITOR C (atrás de dia/data/hora/texto)."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Imagem de fundo — Painel C",
            str(Path.home()),
            "Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff);;Todos (*.*)",
        )
        if not path:
            return
        try:
            img = QImage(path)
            if img.isNull():
                QMessageBox.warning(self, "Fundo C", "Não foi possível carregar a imagem.")
                return
            # limita resolução para não pesar memória
            if max(img.width(), img.height()) > 1920:
                img = img.scaled(1920, 1080, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.bg_image_c = img
            self.bg_image_c_path = path
            try:
                self.preview_compose.update()
                for w in self.weekday_outputs.values():
                    w.update()
            except Exception:
                pass
            self._set_pvw_status(f"Fundo C (imagem) · {Path(path).name}")
        except Exception as e:
            QMessageBox.warning(self, "Fundo C", str(e))

    def clear_bg_image_c(self):
        self.bg_image_c = None
        self.bg_image_c_path = None
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass
        self._set_pvw_status("Imagem de fundo do Painel C removida")

    def _polish_spinboxes(self, root=None):
        """Spins compactos: setas laterais visíveis, caixa mais curta."""
        try:
            root = root or self
            for sp in root.findChildren(QSpinBox):
                try:
                    sp.setMinimumHeight(28)
                    suf = (sp.suffix() or "").strip()
                    if suf and not (sp.suffix() or "").startswith(" "):
                        sp.setSuffix(" " + suf)
                    # largura compacta (como na imagem)
                    if "%" in suf:
                        w = 78
                    elif "px" in suf.lower():
                        w = 88
                    else:
                        try:
                            digits = len(str(sp.maximum()))
                        except Exception:
                            digits = 3
                        w = max(64, 40 + digits * 10 + (14 if suf else 0))
                    sp.setFixedWidth(w)
                    sp.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    sp.setButtonSymbols(QSpinBox.UpDownArrows)
                    sp.setStyleSheet(
                        "QSpinBox{"
                        f"  min-height:28px; max-width:{w}px; padding:2px 18px 2px 4px;"
                        "  background:#121820; color:#E8F0F8;"
                        "  border:1px solid #3A4A5A; border-radius:5px;"
                        "}"
                        "QSpinBox::up-button, QSpinBox::down-button{"
                        "  width:16px; border-left:1px solid #3A4A5A; background:#1A2430;"
                        "}"
                        "QSpinBox::up-button:hover, QSpinBox::down-button:hover{"
                        "  background:#2A3A4A;"
                        "}"
                        "QSpinBox::up-arrow{ width:8px; height:8px; }"
                        "QSpinBox::down-arrow{ width:8px; height:8px; }"
                    )
                except Exception:
                    pass
            for cb in root.findChildren(QComboBox):
                try:
                    cb.setMinimumHeight(28)
                    if cb.minimumWidth() < 72:
                        cb.setMinimumWidth(72)
                except Exception:
                    pass
        except Exception as e:
            print("[polish spins]", e)

    def _bg_dual_a_toggled(self, on):
        self.bg_dual_a = bool(on)
        try:
            self.preview.update()
            self.refresh_outputs()
        except Exception:
            pass
        self._set_pvw_status(
            "Painel A · 2 cores horizontais ON" if self.bg_dual_a else "Painel A · fundo único"
        )

    def _bg_split_a_changed(self, v):
        try:
            self.bg_split_a = max(0.30, min(0.90, int(v) / 100.0))
        except Exception:
            self.bg_split_a = 0.72
        try:
            self.preview.update()
            self.refresh_outputs()
        except Exception:
            pass


    def _bg_dual_c_toggled(self, on):
        self.bg_dual_c = bool(on)
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass
        self._set_pvw_status(
            "Painel C · 2 cores horizontais ON" if self.bg_dual_c else "Painel C · fundo único"
        )

    def _bg_split_c_changed(self, v):
        try:
            self.bg_split_c = max(0.30, min(0.90, int(v) / 100.0))
        except Exception:
            self.bg_split_c = 0.72
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass

    def pick_bg_panel(self, which="a"):
        """Escolhe cor de fundo do Painel A (topo/baixo) ou C (topo/baixo)."""
        which = (which or "a").lower()
        if which == "c":
            initial = getattr(self, "bg_color_c", "#000000") or "#000000"
            title = "Fundo SUPERIOR do Painel C (MONITOR C)"
        elif which == "c2":
            initial = getattr(self, "bg_color_c_bottom", "#111111") or "#111111"
            title = "Fundo INFERIOR do Painel C (MONITOR C)"
        elif which == "a2":
            initial = getattr(self, "bg_color_a_bottom", "#111111") or "#111111"
            title = "Fundo INFERIOR do Painel A (frase / aviso)"
        else:
            initial = getattr(self, "bg_color_a", "#000000") or "#000000"
            title = "Fundo SUPERIOR do Painel A (cronômetro)"
        col = QColorDialog.getColor(QColor(initial), self, title)
        if not col.isValid():
            return
        hx = col.name()
        try:
            lum = 0.299 * col.red() + 0.587 * col.green() + 0.114 * col.blue()
            fg = "#000" if lum > 140 else "#fff"
        except Exception:
            fg = "#fff"
        if which == "c":
            self.bg_color_c = hx
            try:
                self.btn_bg_color_c.setStyleSheet(
                    f"QPushButton{{background:{hx}; color:{fg}; font-weight:800; "
                    f"padding:4px 10px; min-height:28px; border:1px solid #4A5A6A; border-radius:5px;}}"
                )
            except Exception:
                pass
            try:
                self.preview_compose.update()
                for w in self.weekday_outputs.values():
                    w.update()
            except Exception:
                pass
            self._set_pvw_status(f"Fundo C (topo) · {hx}")
        elif which == "c2":
            self.bg_color_c_bottom = hx
            try:
                self.btn_bg_color_c2.setStyleSheet(
                    f"QPushButton{{background:{hx}; color:{fg}; font-weight:800; "
                    f"padding:4px 10px; min-height:28px; border:1px solid #4A5A6A; border-radius:5px;}}"
                )
            except Exception:
                pass
            if not getattr(self, "bg_dual_c", False):
                self.bg_dual_c = True
                try:
                    self.chk_bg_dual_c.blockSignals(True)
                    self.chk_bg_dual_c.setChecked(True)
                    self.chk_bg_dual_c.blockSignals(False)
                except Exception:
                    pass
            try:
                self.preview_compose.update()
                for w in self.weekday_outputs.values():
                    w.update()
            except Exception:
                pass
            self._set_pvw_status(f"Fundo C (baixo) · {hx}")
        elif which == "a2":
            self.bg_color_a_bottom = hx
            try:
                self.btn_bg_color_a2.setStyleSheet(
                    f"background:{hx}; color:{fg}; font-weight:800; padding:4px 10px;"
                )
            except Exception:
                pass
            # ativa dual automaticamente ao escolher a 2ª cor
            if not getattr(self, "bg_dual_a", False):
                self.bg_dual_a = True
                try:
                    self.chk_bg_dual_a.blockSignals(True)
                    self.chk_bg_dual_a.setChecked(True)
                    self.chk_bg_dual_a.blockSignals(False)
                except Exception:
                    pass
            try:
                self.preview.update()
                self.refresh_outputs()
            except Exception:
                pass
            self._set_pvw_status(f"Fundo A (baixo) · {hx}")
        else:
            self.bg_color_a = hx
            try:
                self.btn_bg_color_a.setStyleSheet(
                    f"background:{hx}; color:{fg}; font-weight:800; padding:4px 10px;"
                )
            except Exception:
                pass
            try:
                self.preview.update()
                self.refresh_outputs()
            except Exception:
                pass
            self._set_pvw_status(f"Fundo A (topo) · {hx}")


    def center_texts(self):
        """Layout padrão: cronômetro centralizado/expandido; aviso no rodapé."""
        self.pos_crono = (0.50, 0.48)
        self.pos_clock = (0.50, 0.72)
        self.pos_aviso = (0.50, 0.88)
        self.pos_weekday = (0.50, 0.42)
        self._pos_crono_before_aviso = None
        # se aviso estiver ativo, sobe o cronômetro para o topo
        if getattr(self, "aviso_active", False):
            self._layout_crono_for_aviso(True)
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass
        try:
            self.preview_compose.update()
        except Exception:
            pass
        for w in getattr(self, "weekday_outputs", {}).values():
            try:
                w.update()
            except Exception:
                pass

    def _monitor_indices(self, combo):
        """Telas onde a saída abre — nunca cobrindo o painel por padrão.

        Com telão em tela estendida, saída mirando a tela do painel sem
        escolha explícita é redirecionada para a externa (v1.3.8).
        """
        screens = QGuiApplication.screens()
        panel = self._moderator_screen_index()
        explicit = bool(combo.property("_user_picked")) if combo is not None else False
        data = combo.currentData() if combo is not None else None
        idxs, redirected, covers = resolve_output_indices(
            data, panel, len(screens), explicit=explicit)
        self._last_route_note = ""
        if redirected and idxs:
            self._last_route_note = (
                f"roteamento ajustado p/ tela {idxs[0] + 1} (telão) — "
                "painel livre na tela do Mac")
        elif covers and len(screens) > 1:
            self._last_route_note = (
                "ATENÇÃO: saída na tela do painel (escolha sua) — "
                "Esc ou FECHAR SAÍDAS devolve o painel")
        elif covers:
            self._last_route_note = (
                "só 1 tela detectada: se o telão estiver espelhado, "
                "mude p/ tela estendida p/ manter o painel no Mac")
        return idxs

    def _outputs_diag_text(self, prefix="SAÍDAS"):
        """Diagnóstico visível: telas detectadas e destino de cada saída."""
        try:
            screens = QGuiApplication.screens()
            panel = self._moderator_screen_index()
            parts = []
            for i, scr in enumerate(screens):
                g = scr.geometry()
                role = "painel" if i == panel else "telão"
                parts.append(f"tela {i + 1} {g.width()}×{g.height()} ({role})")
            dests = []
            groups = (
                ("cronômetro/relógio", getattr(self, "outputs", {})),
                ("dia da semana", getattr(self, "weekday_outputs", {})),
                ("captura", getattr(self, "capture_outputs", {})),
            )
            for name, dct in groups:
                for w in list((dct or {}).values()):
                    try:
                        dests.append(f"{name} → tela {int(w._screen_idx) + 1}")
                    except Exception:
                        pass
            text = f"{prefix} · " + " · ".join(parts)
            if dests:
                text += " · " + " · ".join(dests)
            text += " · painel na tela do Mac"
            note = getattr(self, "_last_route_note", "")
            if note:
                text += f" · {note}"
            return text
        except Exception:
            return prefix

    def _keep_panel_operable(self):
        """Painel visível e operável na tela do Mac após abrir saídas."""
        try:
            if self.isMinimized():
                self.showNormal()
            self.show()
            self.raise_()
            self.activateWindow()
        except Exception:
            pass


    # ---- botões Telão: roxo translúcido fixo · verde quando acionado ----
    _PROJ_BTN_IDLE = (
        "background: rgba(120, 60, 180, 0.55);"
        "color:#F5E8FF; border:1px solid rgba(180, 120, 230, 0.85);"
        "border-top:1px solid rgba(220, 180, 255, 0.7);"
        "border-bottom:2px solid rgba(40, 10, 70, 0.9); border-radius:6px;"
        "padding:4px 10px; font-weight:700; min-height:24px;"
    )
    _PROJ_BTN_ACTIVE = (
        "background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
        "stop:0 #4AD070, stop:1 #1A8040);"
        "color:#FFFFFF; border:1px solid #80F0A0;"
        "border-bottom:2px solid #0A4020; border-radius:6px;"
        "padding:4px 10px; font-weight:700; min-height:24px;"
    )
    _PROJ_BTN_NAMES = (
        "btn_proj_crono", "btn_proj_clock", "btn_proj_both",
        "btn_proj_weekday", "btn_proj_cap", "btn_aviso_telao",
    )


    # ===== v1.6.3: desligar cada tela (botão amarelo -> vermelho) =====
    _SCREEN_OFF_LABELS = {
        "crono": "tela só do cronômetro",
        "clock": "tela só do relógio",
        "both": "tela do cronômetro + relógio juntos",
        "cap": "tela da captura (Monitor B)",
        "weekday": "tela do dia/data/hora (Monitor C)",
    }
    _SCREEN_OFF_YELLOW = (
        "QPushButton{background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
        " stop:0 #FFF8CC, stop:1 #FFE680); color:#5A4300;"
        " border:1px solid #D9B83C; border-bottom:2px solid #B8962A;"
        " border-radius:6px; padding:4px 6px; font-weight:800;"
        " font-size:11px; min-height:24px;}"
        "QPushButton:hover{background:#FFF3B0; color:#3D2E00;}"
    )
    _SCREEN_OFF_RED = (
        "QPushButton{background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
        " stop:0 #E53935, stop:1 #B71C1C); color:#FFFFFF;"
        " border:1px solid #FF8A80; border-bottom:2px solid #6D0000;"
        " border-radius:6px; padding:4px 6px; font-weight:800;"
        " font-size:11px; min-height:24px;}"
        "QPushButton:hover{background:#C62828; color:#FFFFFF;}"
    )

    def _make_screen_off_btn(self, key, label):
        """Botão independente de desligar AQUELA tela, debaixo do
        respectivo "→ Telão": amarelo claro normal, vermelho quando
        acionado (tela desligada)."""
        btn = QPushButton("⏻ Desligar esta tela")
        btn.setCheckable(True)
        btn.setMinimumHeight(28)
        btn.setToolTip(
            f"Desliga só a {label}, sem mexer nas outras telas.\n"
            "Acionar de novo religa no mesmo monitor/roteamento.")
        btn.setStyleSheet(self._SCREEN_OFF_YELLOW)
        if not hasattr(self, "_screen_off"):
            self._screen_off = {}
        if not hasattr(self, "_screen_off_btns"):
            self._screen_off_btns = {}
        self._screen_off.setdefault(key, False)
        self._screen_off_btns[key] = btn
        btn.clicked.connect(
            lambda _checked=False, k=key: self.toggle_screen_off(k))
        return btn

    # v1.7.0: largura única da coluna do trio (Telão/Desligar/
    # Blackout) — igual em todos os monitores, alinhada à direita
    _TRIO_BTN_W = 152

    def _make_blackout_btn(self, tooltip):
        """Botão Blackout de UM monitor (individual, v1.7.0)."""
        btn = QPushButton("Blackout")
        btn.setCheckable(True)
        btn.setMinimumHeight(30)
        btn.setToolTip(tooltip + "\nAcionar de novo mostra a tela.")
        return btn

    def _telao_btn_column(self, proj_btn, off_btn, blackout_btn=None,
                          expand=False):
        """Coluna à direita: → Telão / Desligar tela / Blackout.

        v1.7.0: os três alinhados em coluna, mesmo tamanho e
        formato em todos os monitores (152px de largura).
        """
        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(3)
        btns = [proj_btn, off_btn]
        if blackout_btn is not None:
            btns.append(blackout_btn)
        for b in btns:
            b.setFixedWidth(self._TRIO_BTN_W)
            b.setMinimumHeight(30)
            b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        for b in btns:
            col.addWidget(b)
        return col

    def _blackout_btns_a(self):
        """Os botões de blackout do Monitor A (sincronizados)."""
        return [b for b in (getattr(self, "btn_blackout_crono", None),
                            getattr(self, "btn_blackout_clock", None),
                            getattr(self, "btn_blackout", None),
                            getattr(self, "btn_studio_blackout", None))
                if b is not None]

    def _sync_blackout_btns(self, btns, on, main_text=True):
        for b in btns:
            try:
                b.blockSignals(True)
                b.setChecked(bool(on))
                if main_text and b is not getattr(
                        self, "btn_studio_blackout", None):
                    b.setText("Mostrar" if on else "Blackout")
                b.blockSignals(False)
            except Exception:
                pass

    def _set_screen_off_state(self, key, off):
        """Atualiza estado + cor/texto do botão, sem disparar clique.
        Amarelo = tela habilitada; vermelho = desligada por este botão."""
        off = bool(off)
        if not hasattr(self, "_screen_off"):
            self._screen_off = {}
        self._screen_off[key] = off
        btn = (getattr(self, "_screen_off_btns", {}) or {}).get(key)
        if btn is None:
            return
        label = self._SCREEN_OFF_LABELS.get(key, "esta tela")
        try:
            btn.blockSignals(True)
            btn.setChecked(off)
            btn.blockSignals(False)
            if off:
                btn.setText("⏻ DESLIGADA — religar")
                btn.setStyleSheet(self._SCREEN_OFF_RED)
                btn.setToolTip(
                    f"A {label} está DESLIGADA.\n"
                    "Clique para religar no mesmo monitor/roteamento.")
            else:
                btn.setText("⏻ Desligar esta tela")
                btn.setStyleSheet(self._SCREEN_OFF_YELLOW)
                btn.setToolTip(
                    f"Desliga só a {label}, sem mexer nas outras telas.\n"
                    "Acionar de novo religa no mesmo monitor/roteamento.")
        except Exception:
            pass

    def _reset_all_screen_off(self):
        for key in list(getattr(self, "_screen_off", {}) or {}):
            self._set_screen_off_state(key, False)

    def _close_one_screen(self, key):
        """Fecha SÓ as janelas daquela saída (sem resetar blackout,
        sem parar cronômetro/vídeos/mosaico, sem fechar o painel)."""
        if key in ("crono", "clock", "both"):
            for k in [k for k in list(self.outputs.keys())
                      if k.startswith(key + "_")]:
                try:
                    self.outputs[k].close()
                except Exception:
                    pass
                self.outputs.pop(k, None)
            self._clear_proj_btn(getattr(self, f"btn_proj_{key}", None))
        elif key == "cap":
            for w in list(self.capture_outputs.values()):
                try:
                    w.close()
                except Exception:
                    pass
            self.capture_outputs.clear()
            self._clear_proj_btn(getattr(self, "btn_proj_cap", None))
        elif key == "weekday":
            for w in list(self.weekday_outputs.values()):
                try:
                    w.close()
                except Exception:
                    pass
            self.weekday_outputs.clear()
            self._clear_proj_btn(getattr(self, "btn_proj_weekday", None))

    def toggle_screen_off(self, key):
        """Acionado: desliga só aquela tela (botão vermelho). Acionar
        de novo: religa aquela tela no mesmo roteamento (amarelo)."""
        label = self._SCREEN_OFF_LABELS.get(key, "esta tela")
        if (getattr(self, "_screen_off", {}) or {}).get(key):
            # religar: project_* limpa o estado e projeta no roteamento atual
            if key in ("crono", "clock", "both"):
                self.project(key)
            elif key == "cap":
                self.project_capture()
            elif key == "weekday":
                self.project_weekday()
            self._set_screen_off_state(key, False)
            self._keep_panel_operable()
            return
        self._set_screen_off_state(key, True)
        self._close_one_screen(key)
        self._set_pvw_status(f"Tela DESLIGADA · {label} (as outras seguem)")
        try:
            if self.isMinimized():
                self.showNormal()
            self.show()
            self.raise_()
            self.activateWindow()
        except Exception:
            pass

    def _style_proj_btn_idle(self, btn):
        if btn is None:
            return
        try:
            btn.setStyleSheet(self._PROJ_BTN_IDLE)
        except Exception:
            pass

    def _apply_all_proj_btn_idle(self):
        for name in self._PROJ_BTN_NAMES:
            try:
                self._style_proj_btn_idle(getattr(self, name, None))
            except Exception:
                pass

    def _mark_proj_btn_active(self, btn):
        """Botão acionado fica verde; os demais voltam ao roxo translúcido."""
        if btn is None:
            return
        try:
            for name in self._PROJ_BTN_NAMES:
                other = getattr(self, name, None)
                if other is None:
                    continue
                if other is btn:
                    other.setStyleSheet(self._PROJ_BTN_ACTIVE)
                else:
                    # mantém verde se ainda estiver em _active_proj_btns (vários telões)
                    act = getattr(self, "_active_proj_btns", None) or set()
                    if other in act:
                        other.setStyleSheet(self._PROJ_BTN_ACTIVE)
                    else:
                        other.setStyleSheet(self._PROJ_BTN_IDLE)
            act = getattr(self, "_active_proj_btns", None)
            if not isinstance(act, set):
                act = set()
                self._active_proj_btns = act
            act.add(btn)
        except Exception:
            pass

    def _clear_proj_btn(self, btn):
        if btn is None:
            return
        try:
            self._style_proj_btn_idle(btn)
            act = getattr(self, "_active_proj_btns", None)
            if act is not None:
                act.discard(btn)
        except Exception:
            pass

    def _clear_all_proj_btns(self):
        for name in self._PROJ_BTN_NAMES:
            self._clear_proj_btn(getattr(self, name, None))
        try:
            if not self.outputs:
                for name in ("btn_proj_crono", "btn_proj_clock", "btn_proj_both"):
                    self._clear_proj_btn(getattr(self, name, None))
        except Exception:
            pass

    def _set_combo_lang_silent(self, combo, code):
        """Posiciona combo no idioma sem disparar signal."""
        if combo is None:
            return
        try:
            combo.blockSignals(True)
            for i in range(combo.count()):
                if combo.itemData(i) == code:
                    combo.setCurrentIndex(i)
                    break
            combo.blockSignals(False)
        except Exception:
            try:
                combo.blockSignals(False)
            except Exception:
                pass

    def _refresh_all_lang_views(self):
        """Redesenha cronômetro, captura, dia/data e saídas."""
        try:
            self.preview.update()
        except Exception:
            pass
        try:
            self.preview_compose.update()
        except Exception:
            pass
        try:
            self.preview_capture.update()
        except Exception:
            pass
        try:
            self.refresh_outputs()
        except Exception:
            pass
        for bag in (
            getattr(self, "outputs", {}),
            getattr(self, "weekday_outputs", {}),
            getattr(self, "capture_outputs", {}),
        ):
            for w in list(bag.values()):
                try:
                    w.update()
                except Exception:
                    pass

    def _on_lang_changed(self, *_):
        """Idioma principal: dia/data + propaga para Aviso e Texto captura (sem travar)."""
        try:
            code = self.combo_lang.currentData() or "pt"
        except Exception:
            code = "pt"
        code = str(code)
        self.ui_lang = code
        # fonte CJK (leve)
        if code == "zh":
            for fam in ("Microsoft YaHei", "微软雅黑", "Noto Sans CJK SC", "SimHei", "Arial Unicode MS"):
                try:
                    for combo in (getattr(self, "combo_weekday_font", None),):
                        if combo is None:
                            continue
                        found = False
                        for i in range(combo.count()):
                            if combo.itemText(i) == fam:
                                found = True
                                combo.setCurrentIndex(i)
                                break
                        if not found:
                            combo.insertItem(0, fam)
                            combo.setCurrentIndex(0)
                    self.weekday_font_family = fam
                    break
                except Exception:
                    continue
        try:
            self._weekday_compose()
        except Exception:
            pass
        # propaga em micro-tarefas para não empilhar paint/tradução na mesma batida
        def _prop_aviso():
            try:
                self._set_combo_lang_silent(getattr(self, "combo_aviso_lang", None), code)
                self._apply_aviso_lang(code, from_main=True)
            except Exception as e:
                print("[lang→aviso]", e)

        def _prop_cap():
            try:
                self._set_combo_lang_silent(getattr(self, "combo_cap_lang", None), code)
                self._apply_cap_lang(code, from_main=True)
            except Exception as e:
                print("[lang→cap]", e)
            try:
                self._refresh_all_lang_views()
            except Exception:
                pass
            try:
                name = lang_pack(code).get("name", code)
                self._set_pvw_status(f"Idioma · {name} (dia/data + aviso + captura)")
            except Exception:
                pass

        try:
            QTimer.singleShot(0, _prop_aviso)
            QTimer.singleShot(30, _prop_cap)
        except Exception:
            _prop_aviso()
            _prop_cap()

    def project(self, role):
        # projetar pelo "→ Telão" religa aquela tela (botão volta amarelo)
        self._set_screen_off_state(role, False)
        if role == "crono":
            idxs = self._monitor_indices(self.combo_crono_mon)
            btn = getattr(self, "btn_proj_crono", None)
        elif role == "clock":
            idxs = self._monitor_indices(self.combo_clock_mon)
            btn = getattr(self, "btn_proj_clock", None)
        else:
            idxs = self._monitor_indices(self.combo_both_mon)
            btn = getattr(self, "btn_proj_both", None)

        for k in [k for k in list(self.outputs.keys()) if k.startswith(role + "_")]:
            try:
                self.outputs[k].close()
            except Exception:
                pass
            self.outputs.pop(k, None)

        out_role = "both" if role == "both" else role
        for i in idxs:
            key = f"{role}_{i}"
            w = OutputDisplay(self, role=out_role)
            w.set_blackout(self._blackout)
            w.show_on_screen(i, fullscreen=True)
            self.outputs[key] = w
        self._keep_panel_operable()
        self._set_pvw_status(self._outputs_diag_text(f"TELÃO ativo · {role}"))
        self._mark_proj_btn_active(btn)

    def refresh_outputs(self):
        for w in self.outputs.values():
            try:
                w.update()
            except Exception:
                pass

    def toggle_blackout(self, on):
        """Blackout INDIVIDUAL do Monitor A (não mexe em B/C)."""
        self._blackout = bool(on)
        for w in self.outputs.values():
            try:
                w.set_blackout(self._blackout)
            except Exception:
                pass
        self._sync_blackout_btns(self._blackout_btns_a(), on)

    def _moderator_screen_index(self):
        """Índice do monitor onde está a mesa de controle (moderador)."""
        try:
            scr = self.screen()
            screens = QGuiApplication.screens()
            if scr is not None and screens:
                for i, s in enumerate(screens):
                    if s is scr:
                        return i
        except Exception:
            pass
        try:
            primary = QGuiApplication.primaryScreen()
            screens = QGuiApplication.screens()
            if primary is not None and screens:
                for i, s in enumerate(screens):
                    if s is primary:
                        return i
        except Exception:
            pass
        return 0

    def _close_outputs_on_screen(self, screen_idx: int):
        """Fecha só as janelas de saída que estão naquele monitor."""
        closed = 0

        def _purge(dct):
            nonlocal closed
            if not dct:
                return
            for key in list(dct.keys()):
                w = dct.get(key)
                if w is None:
                    dct.pop(key, None)
                    continue
                try:
                    w_idx = int(getattr(w, "_screen_idx", -999))
                except Exception:
                    w_idx = -999
                # também compara geometria se índice falhar
                same = w_idx == int(screen_idx)
                if not same:
                    try:
                        screens = QGuiApplication.screens()
                        if 0 <= int(screen_idx) < len(screens):
                            mg = screens[int(screen_idx)].geometry()
                            wg = w.geometry()
                            same = wg.center() in mg or mg.contains(wg.center())
                    except Exception:
                        same = False
                if same:
                    try:
                        w.close()
                    except Exception:
                        pass
                    dct.pop(key, None)
                    closed += 1

        try:
            _purge(self.outputs)
        except Exception:
            pass
        try:
            _purge(getattr(self, "weekday_outputs", {}))
        except Exception:
            pass
        try:
            _purge(getattr(self, "capture_outputs", {}))
        except Exception:
            pass
        return closed


    # ---------- CAPTURA 1080p + OVERLAY ----------




    # ----- v1.7.0: fundo abstrato animado do Monitor C -----
    def _bg_c_anim_ensure_timer(self):
        if getattr(self, "_bg_c_anim_timer", None) is None:
            timer = QTimer(self)
            timer.setInterval(BG_C_DT_MS)  # ~15 fps
            timer.timeout.connect(self._bg_c_anim_tick)
            self._bg_c_anim_timer = timer
        return self._bg_c_anim_timer

    def _bg_c_anim_set_on(self, on):
        self.bg_c_anim_on = bool(on)
        timer = self._bg_c_anim_ensure_timer()
        if self.bg_c_anim_on:
            self._bg_c_anim_t0 = time.time()
            self._bg_c_anim_accum = 0.0
            self._bg_c_anim_last = time.monotonic()
            self._bg_c_anim_frame = None
            timer.start()
            label = dict(BG_C_PATTERNS).get(self.bg_c_anim_kind, "")
            self._set_pvw_status(
                f"Monitor C: fundo animado ligado ({label})")
        else:
            timer.stop()
            self._bg_c_anim_frame = None
            self._set_pvw_status("Monitor C: fundo animado desligado")
        self._bg_c_anim_repaint()

    def _bg_c_anim_kind_changed(self, *_):
        try:
            kind = self.combo_bg_c_anim.currentData()
        except Exception:
            kind = None
        if kind:
            self.bg_c_anim_kind = str(kind)
            self._bg_c_anim_frame = None
            if self.bg_c_anim_on:
                self._bg_c_anim_repaint()

    def _bg_c_anim_intensity_changed(self, v):
        self.bg_c_anim_intensity = max(10, min(100, int(v)))
        try:
            self.lbl_bg_c_anim.setText(f"{self.bg_c_anim_intensity}%")
        except Exception:
            pass
        if self.bg_c_anim_on:
            self._bg_c_anim_repaint()

    def _bg_c_anim_speed_changed(self, v):
        self.bg_c_anim_speed = max(50, min(300, int(v)))
        try:
            self.lbl_bg_c_anim_speed.setText(f"{self.bg_c_anim_speed}%")
        except Exception:
            pass
        if self.bg_c_anim_on:
            self._bg_c_anim_frame = None
            self._bg_c_anim_repaint()

    def _bg_c_anim_time(self):
        """Tempo visual do fundo, já com a velocidade aplicada.

        Acumula pelo relógio real x velocidade: mudar o slider
        acelera/desacelera sem pular o desenho.
        """
        now = time.monotonic()
        last = float(getattr(self, "_bg_c_anim_last", 0.0) or now)
        self._bg_c_anim_last = now
        speed = max(50, min(300, int(
            getattr(self, "bg_c_anim_speed", 160) or 160))) / 100.0
        self._bg_c_anim_accum = float(
            getattr(self, "_bg_c_anim_accum", 0.0) or 0.0) \
            + max(0.0, now - last) * speed
        return self._bg_c_anim_accum

    def _bg_c_anim_current_frame(self):
        """Frame atual do fundo (gera 1x por ciclo do timer)."""
        if self._bg_c_anim_frame is None:
            self._bg_c_anim_frame = _bg_c_abstract_frame(
                self.bg_c_anim_kind, self._bg_c_anim_time())
        return self._bg_c_anim_frame

    def _bg_c_anim_tick(self):
        if not self.bg_c_anim_on:
            return
        self._bg_c_anim_frame = None  # próximo paint gera o novo
        self._bg_c_anim_repaint()

    def _bg_c_anim_repaint(self):
        try:
            self.preview_compose.update()
        except Exception:
            pass
        for w in list(getattr(self, "weekday_outputs", {}).values()):
            try:
                w.update()
            except Exception:
                pass

    def paint_weekday_scene(self, painter, w, h):
        """Dia / data / hora / texto livre em 1920×1080 — cada um com posição própria até as bordas."""
        try:
            bg_top = QColor(getattr(self, "bg_color_c", "#000000") or "#000000")
        except Exception:
            bg_top = QColor(0, 0, 0)
        dual = bool(getattr(self, "bg_dual_c", False))
        if dual:
            try:
                bg_bot = QColor(getattr(self, "bg_color_c_bottom", "#111111") or "#111111")
            except Exception:
                bg_bot = QColor(17, 17, 17)
            try:
                split = float(getattr(self, "bg_split_c", 0.72) or 0.72)
            except Exception:
                split = 0.72
            split = max(0.30, min(0.90, split))
            h_top = int(h * split)
            painter.fillRect(0, 0, w, h_top, bg_top)
            painter.fillRect(0, h_top, w, h - h_top, bg_bot)
        else:
            painter.fillRect(0, 0, w, h, bg_top)
        # imagem de fundo do Painel C (cover, atrás dos textos)
        try:
            img_c = getattr(self, "bg_image_c", None)
            if img_c is not None and not img_c.isNull():
                iw, ih = img_c.width(), img_c.height()
                if iw > 0 and ih > 0:
                    scale = max(w / float(iw), h / float(ih))
                    dw, dh = int(iw * scale), int(ih * scale)
                    ox, oy = (w - dw) // 2, (h - dh) // 2
                    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
                    painter.drawImage(QRect(ox, oy, dw, dh), img_c)
        except Exception:
            pass
        # v1.7.0: fundo abstrato animado (preto, discreto) atrás
        # da escrita — por cima das cores/imagem, atrás dos textos
        if getattr(self, "bg_c_anim_on", False):
            try:
                frame = self._bg_c_anim_current_frame()
                if frame is not None and not frame.isNull():
                    painter.fillRect(0, 0, w, h, QColor(0, 0, 0))
                    painter.save()
                    painter.setOpacity(max(0.10, min(1.0, int(
                        getattr(self, "bg_c_anim_intensity", 55) or 55)
                        / 100.0)))
                    painter.setRenderHint(
                        QPainter.SmoothPixmapTransform, False)
                    painter.drawImage(QRect(0, 0, w, h), frame)
                    painter.restore()
            except Exception:
                pass
        margin = 0  # permite extremidades
        family = getattr(self, "weekday_font_family", "Segoe UI")
        bold = bool(getattr(self, "weekday_bold", True))
        italic = bool(getattr(self, "weekday_italic", False))
        base_color = getattr(self, "weekday_color", "#FFCC66")

        items = []
        if getattr(self, "weekday_show_name", True):
            items.append({
                "key": "name",
                "text": self.weekday_text(),
                "size": max(24, min(900, int(getattr(self, "weekday_font_size", 120)))),
                "color": base_color,
                "pos": getattr(self, "pos_weekday", (0.5, 0.42)),
            })
        if getattr(self, "weekday_show_date", False):
            items.append({
                "key": "date",
                "text": self.weekday_date_text(),
                "size": max(18, min(900, int(getattr(self, "weekday_date_size", 56)))),
                "color": getattr(self, "weekday_date_color", base_color),
                "pos": getattr(self, "pos_weekday_date", (0.5, 0.58)),
            })
        if getattr(self, "weekday_show_time", False):
            items.append({
                "key": "time",
                "text": self.clock_text(),
                "size": max(18, min(900, int(getattr(self, "weekday_time_size", 64)))),
                "color": getattr(self, "weekday_time_color", base_color),
                "pos": getattr(self, "pos_weekday_time", (0.5, 0.72)),
            })

        for it in items:
            font = QFont(family)
            font.setPixelSize(it["size"])
            font.setBold(bold)
            font.setItalic(italic)
            painter.setFont(font)
            painter.setPen(QColor(it["color"]))
            fm = painter.fontMetrics()
            txt = it["text"]
            tw = fm.horizontalAdvance(txt)
            th = fm.height()
            nx, ny = float(it["pos"][0]), float(it["pos"][1])
            cx = nx * w
            cy = ny * h
            half_w, half_h = tw / 2.0, th / 2.0
            if tw < w - 2 * margin:
                cx = max(margin + half_w, min(w - margin - half_w, cx))
            else:
                cx = w / 2.0
            if th < h - 2 * margin:
                cy = max(margin + half_h, min(h - margin - half_h, cy))
            else:
                cy = h / 2.0
            x = int(cx - tw / 2)
            y = int(cy - th / 2 + fm.ascent())
            painter.drawText(x, y, txt)

        # Texto livre (paridade com texto da captura / Painel B)
        if getattr(self, "weekday_text_active", False):
            ft = (getattr(self, "weekday_text_content", "") or "").strip()
            if ft:
                try:
                    pos = getattr(self, "pos_weekday_text", (0.5, 0.88))
                    draw_overlay_text_1080(
                        painter, ft,
                        getattr(self, "weekday_text_color", "#FFEE88"),
                        int(getattr(self, "weekday_text_font", 48) or 48),
                        float(pos[0]), float(pos[1]),
                        w, h,
                        family=getattr(self, "weekday_text_family", "Segoe UI"),
                        bold=bool(getattr(self, "weekday_text_bold", True)),
                        italic=bool(getattr(self, "weekday_text_italic", False)),
                        underline=bool(getattr(self, "weekday_text_underline", False)),
                        align=str(getattr(self, "weekday_text_align", "center") or "center"),
                    )
                except Exception:
                    pass


    def paint_crono_clock_scene(self, painter, w, h, role="both"):
        """Cena cronômetro/relógio em resolução fixa w×h (1920×1080)."""
        try:
            bg_top = QColor(getattr(self, "bg_color_a", "#000000") or "#000000")
        except Exception:
            bg_top = QColor(0, 0, 0)
        dual = bool(getattr(self, "bg_dual_a", False))
        if dual:
            try:
                bg_bot = QColor(getattr(self, "bg_color_a_bottom", "#111111") or "#111111")
            except Exception:
                bg_bot = QColor(17, 17, 17)
            try:
                split = float(getattr(self, "bg_split_a", 0.72) or 0.72)
            except Exception:
                split = 0.72
            split = max(0.30, min(0.90, split))
            h_top = int(h * split)
            painter.fillRect(0, 0, w, h_top, bg_top)
            painter.fillRect(0, h_top, w, h - h_top, bg_bot)
        else:
            painter.fillRect(0, 0, w, h, bg_top)
        if getattr(self, "expired_active", False) and role in ("crono", "both"):
            painter.fillRect(0, 0, w, h, QColor(90, 10, 10))
            # acima: tempo excedente crescente (+0:00, +0:01, …)
            try:
                ot = max(0, int(float(getattr(self, "overtime_seconds", 0) or 0)))
                oh, rem = divmod(ot, 3600)
                om, os_ = divmod(rem, 60)
                if oh > 0:
                    ot_txt = f"+{oh:d}:{om:02d}:{os_:02d}"
                else:
                    ot_txt = f"+{om:d}:{os_:02d}"
            except Exception:
                ot_txt = "+0:00"
            draw_overlay_text_1080(painter, ot_txt, "#FFE080", 72, 0.5, 0.38, w, h)
            # abaixo: frase TEMPO ESGOTADO (idioma do aviso / UI)
            draw_overlay_text_1080(
                painter,
                sys_str(getattr(self, "ui_lang", None) or getattr(self, "aviso_lang", "pt") or "pt", "expired"),
                "#FFEEEE", 96, 0.5, 0.55, w, h,
            )
            return
        if role in ("crono", "both") and self.show_crono:
            draw_overlay_text_1080(
                painter, self.crono_text(), self.color_crono, self.font_crono,
                self.pos_crono[0], self.pos_crono[1], w, h,
            )
        if role in ("clock", "both") and self.show_clock:
            draw_overlay_text_1080(
                painter, self.clock_text(), self.color_clock, self.font_clock,
                self.pos_clock[0], self.pos_clock[1], w, h,
            )
        # aviso multi-linha (parágrafos), posição/fonte independentes
        if getattr(self, "aviso_active", False) and role in ("crono", "both", "clock"):
            msg = (getattr(self, "aviso_text", "") or "").strip()
            if msg:
                draw_aviso_block_1080(
                    painter, msg,
                    getattr(self, "aviso_color", "#FFEE88"),
                    getattr(self, "aviso_font", 96),
                    self.pos_aviso[0], self.pos_aviso[1], w, h,
                )
        # rodapé (sempre por cima, se ativo)
        if getattr(self, "footer_active", False):
            ft = (getattr(self, "footer_text", "") or "").strip()
            if ft:
                try:
                    draw_overlay_text_1080(
                        painter, ft,
                        getattr(self, "footer_color", "#FFFFFF"),
                        int(getattr(self, "footer_font", 42) or 42),
                        float(self.pos_footer[0]), float(self.pos_footer[1]),
                        w, h,
                    )
                except Exception:
                    pass

    def paint_capture_scene(self, painter, w, h):
        # evita reentrância, mas nunca trava a câmera para sempre
        if getattr(self, "_paint_cap_busy", False):
            # se ficou preso > 200ms, libera
            import time as _t
            t0 = float(getattr(self, "_paint_cap_busy_t", 0) or 0)
            if t0 and (_t.time() - t0) < 0.20:
                return
        self._paint_cap_busy = True
        try:
            import time as _t
            self._paint_cap_busy_t = _t.time()
            self._paint_capture_scene_impl(painter, w, h)
        finally:
            self._paint_cap_busy = False

    def _paint_capture_scene_impl(self, painter, w, h):
        """Fundo → imagem de fundo (cover) → câmera (formato) → overlays."""
        stage = self.capture
        _mos = bool(getattr(stage, "mosaic_on", False))
        if not _mos:  # mosaico cobre a cena inteira; fill seria redundante
            painter.fillRect(0, 0, w, h, stage.bg_color)
        # v1.5.1: suavização de pixmap é o custo caro do mosaico no
        # notebook sem GPU dedicada — desligada só com o mosaico ligado.
        painter.setRenderHint(QPainter.SmoothPixmapTransform, not _mos)
        painter.setRenderHint(QPainter.Antialiasing, not _mos)

        def _draw_cover(pix):
            """Fundo cover com bg_scale / bg_pos (responsivo)."""
            if pix is None or pix.isNull():
                return
            pw, ph = max(1, pix.width()), max(1, pix.height())
            ar = pw / float(ph)
            if w / float(max(1, h)) < ar:
                dh0, dw0 = h, int(h * ar)
            else:
                dw0, dh0 = w, int(w / ar)
            sc = max(0.30, min(1.5, float(getattr(stage, "bg_scale", 1.0) or 1.0)))
            dw, dh = max(8, int(dw0 * sc)), max(8, int(dh0 * sc))
            nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
            x = int(float(nx) * w - dw / 2)
            y = int(float(ny) * h - dh / 2)
            if dw >= w:
                x = (w - dw) // 2
            else:
                x = max(0, min(w - dw, x))
            if dh >= h:
                y = (h - dh) // 2
            else:
                y = max(0, min(h - dh, y))
            painter.drawPixmap(QRect(x, y, dw, dh), pix)

        def _draw_media(src, is_pixmap):
            if src is None:
                return
            try:
                if src.isNull():
                    return
                pw, ph = src.width(), src.height()
            except Exception:
                return
            if pw < 1 or ph < 1:
                return
            # fundo isolado (sem câmera): bg_scale / bg_pos
            scale = float(getattr(stage, "bg_scale", 1.0) or 1.0)
            scale = max(0.30, min(3.0, scale))
            ar = pw / float(ph)
            if w / float(h) > ar:
                base_h = h
                base_w = int(base_h * ar)
            else:
                base_w = w
                base_h = int(base_w / ar)
            dw = max(8, int(base_w * scale))
            dh = max(8, int(base_h * scale))
            nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
            x = int(float(nx) * w - dw / 2)
            y = int(float(ny) * h - dh / 2)
            # não vaza do PVW (igual mídia 2)
            if dw >= w:
                x = (w - dw) // 2
            else:
                x = max(0, min(w - dw, x))
            if dh >= h:
                y = (h - dh) // 2
            else:
                y = max(0, min(h - dh, y))
            if is_pixmap:
                painter.drawPixmap(QRect(x, y, dw, dh), src)
            else:
                painter.drawImage(QRect(x, y, dw, dh), src)

        # v1.5.0: mosaico ligado ocupa a cena (fundo/câmera/vídeo-sobre
        # ficam guardados e voltam ao desligar); overlays seguem por cima.
        mosaic_on = bool(getattr(stage, "mosaic_on", False))
        if mosaic_on:
            try:
                self._draw_mosaic_scene(painter, w, h)
            except Exception:
                pass
        cam_on = (
            stage.show_camera
            and stage.camera_on
            and stage.camera_frame is not None
            and not stage.camera_frame.isNull()
        )
        vf = getattr(stage, "video_frame", None)
        has_vid = vf is not None and not vf.isNull()
        has_img = (
            stage.show_image
            and stage.image is not None
            and not stage.image.isNull()
        ) or has_vid

        # 1) fundo / slideshow / vídeo (QImage leve quando for vídeo)
        if has_img and not mosaic_on:
            is_slide = getattr(stage, "bg_kind", "") == "slideshow"
            frame = getattr(stage, "slide_frame", None)
            if is_slide and frame is not None and not frame.isNull():
                # frame já é 1920×1080 padronizado — desenha contido no canvas
                painter.drawPixmap(0, 0, w, h, frame)
            elif has_vid and getattr(stage, "bg_kind", "") == "video":
                # fundo em tela: desenho direto (leve, sem cópia de frame)
                pw, ph = max(1, vf.width()), max(1, vf.height())
                ar = pw / float(ph)
                sc = max(0.08, min(2.0, float(getattr(stage, "bg_scale", 1.0) or 1.0)))
                if w / float(max(1, h)) > ar:
                    dh = max(16, int(h * sc))
                    dw = max(16, int(dh * ar))
                else:
                    dw = max(16, int(w * sc))
                    dh = max(16, int(dw / ar))
                nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
                x = int(float(nx) * w - dw / 2)
                y = int(float(ny) * h - dh / 2)
                x, y, dw, dh = clamp_rect_inside(x, y, dw, dh, w, h)
                painter.drawImage(QRect(x, y, dw, dh), vf)
            else:
                if cam_on:
                    _draw_cover(stage.image)
                else:
                    _draw_media(stage.image, True)

        # 1b) 2º vídeo/imagem SOBRE — formatos (redondo/vertical/quadrado) sem copiar frame
        try:
            vf2 = getattr(stage, "video_frame2", None)
            img2 = getattr(stage, "image2", None)
            if getattr(stage, "show_image2", True) and not mosaic_on:
                shape2 = str(getattr(stage, "vid2_shape", "full") or "full").lower()
                sc = max(0.08, min(2.0, float(getattr(stage, "vid2_scale", 0.4) or 0.4)))
                pos2 = getattr(stage, "vid2_pos", (0.8, 0.75))
                if vf2 is not None and not vf2.isNull():
                    draw_shaped_media(painter, vf2, shape2, sc, pos2, w, h, is_qimage=True, smooth=False)
                elif img2 is not None and not img2.isNull():
                    draw_shaped_media(painter, img2, shape2, sc, pos2, w, h, is_qimage=False)
        except Exception:
            pass

        # 2) câmera no formato escolhido
        cam_want = bool(getattr(stage, "show_camera", True) and getattr(stage, "camera_on", False)) and not mosaic_on
        if cam_want and not cam_on:
            # câmera ligada ainda sem frame — retângulo de espera
            try:
                painter.fillRect(QRect(w // 4, h // 4, w // 2, h // 2), QColor(20, 40, 60))
                painter.setPen(QColor(150, 200, 255))
                painter.drawText(QRect(0, h // 2 - 20, w, 40), Qt.AlignCenter, "Câmera…")
            except Exception:
                pass
        if cam_on and not mosaic_on:
            shape = str(getattr(stage, "cam_shape", "full") or "full").lower()
            try:
                draw_shaped_media(
                    painter, stage.camera_frame, shape,
                    getattr(stage, "media_scale", 1.0),
                    getattr(stage, "media_pos", (0.5, 0.5)),
                    w, h, is_qimage=True, smooth=False,
                )
            except Exception:
                pass

        # overlays — valor/fonte/cor/posição INDEPENDENTES do PVW principal
        if stage.overlay_crono:
            col = getattr(self, "color_crono_cap", "#00FFCC")
            try:
                col = self._effective_crono_color_cap()
            except Exception:
                pass
            if getattr(self, "expired_cap_active", False):
                col = "#FF3333"
            draw_overlay_text_1080(
                painter, self.crono_text_cap(),
                col,
                getattr(self, "font_crono_cap", 140),
                getattr(self, "pos_crono_cap", (0.5, 0.42))[0],
                getattr(self, "pos_crono_cap", (0.5, 0.42))[1],
                w, h,
            )
        if stage.overlay_clock:
            draw_overlay_text_1080(
                painter, self.clock_text(),
                getattr(self, "color_clock_cap", "#FFFFFF"),
                getattr(self, "font_clock_cap", 72),
                getattr(self, "pos_clock_cap", (0.5, 0.68))[0],
                getattr(self, "pos_clock_cap", (0.5, 0.68))[1],
                w, h,
            )

        # texto/rodapé SÓ da captura (independente do PVW principal)
        if getattr(self, "footer_cap_active", False):
            ft = (getattr(self, "footer_cap_text", "") or "").strip()
            if ft:
                try:
                    draw_overlay_text_1080(
                        painter, ft,
                        getattr(self, "footer_cap_color", "#FFFFFF"),
                        int(getattr(self, "footer_cap_font", 42) or 42),
                        float(self.pos_footer_cap[0]), float(self.pos_footer_cap[1]),
                        w, h,
                        family=getattr(self, "footer_cap_family", "Segoe UI"),
                        bold=bool(getattr(self, "footer_cap_bold", True)),
                        italic=bool(getattr(self, "footer_cap_italic", False)),
                        underline=bool(getattr(self, "footer_cap_underline", False)),
                        align=str(getattr(self, "footer_cap_align", "center") or "center"),
                    )
                except Exception:
                    pass


    def _vid2_shape_changed(self, *_):
        """Formato do vídeo/imagem SOBRE."""
        try:
            shape = self.combo_vid2_shape.currentData() or "full"
        except Exception:
            shape = "full"
        self.capture.vid2_shape = str(shape)
        try:
            s = float(getattr(self.capture, "vid2_scale", 0.4) or 0.4)
            src = getattr(self.capture, "video_frame2", None) or getattr(self.capture, "image2", None)
            ar = (src.width() / float(max(1, src.height()))) if src is not None and not src.isNull() else (16 / 9)
            nx, ny = getattr(self.capture, "vid2_pos", (0.8, 0.75))
            nx, ny = clamp_camera_norm(nx, ny, s, self.capture.vid2_shape, ar)
            self.capture.vid2_pos = (nx, ny)
        except Exception:
            pass
        try:
            self._cap_composite_t = 0.0
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _cam_shape_changed(self, *_):
        try:
            shape = self.combo_cam_shape.currentData() or "full"
        except Exception:
            shape = "full"
        self.capture.cam_shape = str(shape)
        # PiP / redondo / vertical: se ainda está no centro, joga para o canto (estilo vMix)
        try:
            nx, ny = self.capture.media_pos
            if self.capture.cam_shape in ("square", "circle") and abs(nx - 0.5) < 0.06 and abs(ny - 0.5) < 0.06:
                nx, ny = 0.82, 0.74
            elif self.capture.cam_shape == "vertical" and abs(nx - 0.5) < 0.06 and abs(ny - 0.5) < 0.06:
                nx, ny = 0.80, 0.50
            # re-clamp com o tamanho REAL do shape (libera extremidades)
            s = float(getattr(self.capture, "media_scale", 0.42) or 0.42)
            fr = getattr(self.capture, "camera_frame", None)
            frame_ar = (fr.width() / float(max(1, fr.height()))) if fr is not None and not fr.isNull() else (16 / 9)
            self.capture.media_pos = clamp_camera_norm(nx, ny, s, self.capture.cam_shape, frame_ar)
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _refill_cameras(self):
        # Preserva a câmera selecionada ao recarregar a lista (hot-plug):
        # sem isso o combo voltava para a primeira câmera e o início da
        # captura abria o dispositivo errado.
        try:
            cur = self.combo_cam.currentData()
        except Exception:
            cur = None
        try:
            self.combo_cam.blockSignals(True)
            self.combo_cam.clear()
            if not QT_CAMERA_OK:
                self.combo_cam.addItem("(Qt Multimedia indisponível)", None)
                return
            devices = QMediaDevices.videoInputs()
            if not devices:
                self.combo_cam.addItem("(nenhuma câmera)", None)
                return
            for i, dev in enumerate(devices):
                name = dev.description() or f"Câmera {i+1}"
                self.combo_cam.addItem(name, i)
            if cur is not None:
                j = self.combo_cam.findData(cur)
                if j >= 0:
                    self.combo_cam.setCurrentIndex(j)
        except Exception as e:
            print("[cam list]", e)
            try:
                self.combo_cam.addItem("(erro ao listar)", None)
            except Exception:
                pass
        finally:
            try:
                self.combo_cam.blockSignals(False)
            except Exception:
                pass

    def capture_start_camera(self):
        """Pede a permissão de câmera (macOS) antes de iniciar a captura.

        Sem o pedido explícito, o macOS pode negar em silêncio (por
        exemplo, uma versão antiga sem a descrição de uso gravou a
        negação) e a caixa da captura abre sem imagem e sem aviso.
        """
        self._cam_perm_status = "?"
        try:
            from PySide6.QtCore import QCoreApplication, QCameraPermission
            app = QCoreApplication.instance()
            permission = QCameraPermission()
            status = app.checkPermission(permission)
            self._cam_perm_status = str(status)
            log_error("cam-permission", text=f"checkPermission -> {status}")
            if status == Qt.PermissionStatus.Denied:
                self._set_pvw_status(
                    "Câmera sem permissão — libere em Ajustes do Sistema > "
                    "Privacidade e Segurança > Câmera"
                )
                QMessageBox.information(
                    self, "Câmera",
                    "O acesso à câmera está bloqueado para este programa.\n\n"
                    "No Mac: Ajustes do Sistema > Privacidade e Segurança > "
                    "Câmera, e ligue o A_Media_Cronometro.\n"
                    "Depois escolha a câmera na lista de novo.",
                )
                return
            if status == Qt.PermissionStatus.Undetermined:
                def _after_permission(perm):
                    try:
                        self._cam_perm_status = str(perm.status())
                        log_error(
                            "cam-permission",
                            text=f"requestPermission -> {perm.status()}",
                        )
                        if perm.status() == Qt.PermissionStatus.Granted:
                            self._capture_start_camera_now()
                        else:
                            self._set_pvw_status(
                                "Permissão de câmera negada — libere em "
                                "Ajustes do Sistema > Privacidade e "
                                "Segurança > Câmera"
                            )
                    except Exception as e:
                        log_error("cam-permission-callback", e)
                        self._capture_start_camera_now()
                # PySide6: requestPermission(permission, context, callback)
                # — com 2 argumentos levanta TypeError e o Mac nunca
                # mostra o pedido de permissão.
                try:
                    app.requestPermission(permission, self, _after_permission)
                except TypeError:
                    app.requestPermission(permission, _after_permission)
                return
        except Exception as e:
            self._cam_perm_status = f"erro: {e}"
            log_error("cam-permission", e)
        self._capture_start_camera_now()

    def _check_cam_frames(self, started_at):
        """Se nenhum frame chegou, avisa em vez de deixar a caixa vazia."""
        try:
            last = float(getattr(self, "_last_cam_image_t", 0.0) or 0.0)
            if last < started_at:
                perm = getattr(self, "_cam_perm_status", "?")
                err = getattr(self, "_cam_last_error", "")
                msg = (
                    "Câmera sem imagem — verifique a permissão em Ajustes "
                    "do Sistema > Privacidade e Segurança > Câmera"
                    f" (permissão: {perm}"
                )
                if err:
                    msg += f" · erro: {err}"
                msg += ")"
                self._set_pvw_status(msg)
                log_error("cam-no-frames", text=msg)
        except Exception:
            pass

    def _capture_start_camera_now(self):
        if not QT_CAMERA_OK:
            QMessageBox.warning(self, "Câmera", "Qt Multimedia não disponível neste Python.")
            return
        # lista fresca (hot-plug) antes de abrir
        try:
            self._refill_cameras()
        except Exception:
            pass
        self.capture_stop_camera()
        try:
            devices = list(QMediaDevices.videoInputs() or [])
            if not devices:
                QMessageBox.information(
                    self, "Câmera",
                    "Nenhuma câmera/placa encontrada.\n"
                    "Conecte HDMI/USB e aguarde 2s (reconhecimento automático)."
                )
                return
            idx = self.combo_cam.currentData()
            try:
                idx = int(idx) if idx is not None else 0
            except Exception:
                idx = 0
            idx = max(0, min(idx, len(devices) - 1))
            dev = devices[idx]
            self._camera = QCamera(dev)
            # v1.7.3: negocia formato ≤1080p ~30 fps YUV (sem isso o
            # driver pode entregar 4K/60/MJPEG e saturar a captura)
            self._cam_format_desc = ""
            try:
                _fmts = list(dev.videoFormats() or [])
                _best, _best_score = None, None
                for _f in _fmts:
                    _sz = _f.resolution()
                    _score = _camera_format_score(
                        _sz.width(), _sz.height(),
                        _f.maxFrameRate(), str(_f.pixelFormat()))
                    if _best_score is None or _score > _best_score:
                        _best, _best_score = _f, _score
                if _best is not None:
                    self._camera.setCameraFormat(_best)
                    _sz = _best.resolution()
                    self._cam_format_desc = (
                        f"{_sz.width()}x{_sz.height()}"
                        f"@{_best.maxFrameRate():.0f}")
            except Exception:
                pass
            self._cam_session = QMediaCaptureSession()
            self._cam_sink = QVideoSink(self)
            self._cam_session.setCamera(self._camera)
            self._cam_session.setVideoSink(self._cam_sink)
            try:
                self._attach_capture_audio_input()
            except Exception as e:
                print("[cam audio]", e)
            # v1.7.2: câmera pelo MOTOR da captura (slot 0).
            # Antes: QueuedConnection entregava cada frame na
            # thread da interface, que fazia toImage() em
            # resolução cheia + escala + cópia a ~30-40 fps —
            # era o travamento da captura. Agora o callback
            # (DirectConnection, thread do backend) só guarda o
            # frame na mailbox; conversão/redução por planos e
            # teto de fps rodam na thread do motor, igual ao
            # mosaico. Sem motor, cai no caminho antigo.
            self._cap_engine_ensure()
            self._cap_engine_bump(0)
            self._cam_frame_cb = (
                lambda frame: self._ingest_video_frame(frame, 0))
            try:
                self._cam_sink.videoFrameChanged.connect(
                    self._cam_frame_cb,
                    Qt.ConnectionType.DirectConnection)
            except Exception:
                try:
                    self._cam_sink.videoFrameChanged.connect(
                        self._on_cam_frame)
                except Exception:
                    pass
            # log de erros da câmera (mostra o erro real na barra de status)
            self._cam_last_error = ""
            try:
                if hasattr(self._camera, "errorOccurred"):
                    def _cam_error(*args):
                        try:
                            txt = ""
                            for a in args:
                                s = str(a)
                                if s and "Error" not in s:
                                    txt = s
                            self._cam_last_error = txt or str(args)
                            log_error("cam-error", text=str(args))
                            self._set_pvw_status(
                                f"Erro na câmera: {self._cam_last_error}"
                            )
                        except Exception:
                            pass
                    self._camera.errorOccurred.connect(_cam_error)
            except Exception:
                pass
            self._cam_busy = False
            self._last_cam_frame_t = 0.0
            self._last_cam_image_t = 0.0
            self._paint_cap_busy = False
            self._cap_composite_t = 0.0
            self.capture.camera_on = True
            self.capture.show_camera = True
            try:
                ph = QImage(640, 360, QImage.Format_RGB32)
                ph.fill(QColor(20, 40, 60))
                self.capture.camera_frame = ph
            except Exception:
                pass
            try:
                if hasattr(self._camera, "setActive"):
                    self._camera.setActive(True)
            except Exception:
                pass
            try:
                self._camera.start()
            except Exception:
                pass
            # Se nenhum frame chegar em 4 s, avisa na barra de status
            # (permissão negada em silêncio, placa sem sinal etc.).
            try:
                started_at = time.time()
                QTimer.singleShot(
                    4000, lambda: self._check_cam_frames(started_at)
                )
            except Exception:
                pass
            try:
                self.preview_capture.update()
                for w in list(getattr(self, "capture_outputs", {}).values()):
                    w.update()
            except Exception:
                pass
            self._set_pvw_status(
                f"Câmera ON · {dev.description()}"
                + (f" · {self._cam_format_desc}"
                   if getattr(self, "_cam_format_desc", "") else ""))
            try:
                QTimer.singleShot(800, self._cam_watchdog)
                QTimer.singleShot(2000, self._cam_watchdog)
            except Exception:
                pass
        except Exception as e:
            QMessageBox.warning(self, "Câmera", f"Falha ao abrir câmera:\n{e}")
            self.capture_stop_camera()

    def _cam_watchdog(self):
        """Se a câmera está ON mas sem frames reais, tenta reativar o pipeline."""
        try:
            if not getattr(self.capture, "camera_on", False):
                return
            if self._camera is None or self._cam_session is None:
                return
            last = float(getattr(self, "_last_cam_frame_t", 0.0) or 0.0)
            # se nunca chegou frame útil em ~1.5s após start
            if last > 0 and (time.time() - last) < 1.5:
                return
            try:
                if hasattr(self._camera, "setActive"):
                    self._camera.setActive(True)
                self._camera.start()
            except Exception:
                pass
            # re-liga o sink (algumas placas “perdem” o callback)
            try:
                if self._cam_sink is not None:
                    try:
                        self._cam_session.setVideoSink(self._cam_sink)
                    except Exception:
                        pass
                    _cb = getattr(self, "_cam_frame_cb", None) \
                        or self._on_cam_frame
                    try:
                        self._cam_sink.videoFrameChanged.disconnect(_cb)
                    except Exception:
                        pass
                    try:
                        self._cam_sink.videoFrameChanged.connect(
                            _cb, Qt.ConnectionType.DirectConnection
                        )
                    except Exception:
                        self._cam_sink.videoFrameChanged.connect(_cb)
            except Exception:
                pass
            self._cam_busy = False
            try:
                self.preview_capture.update()
            except Exception:
                pass
            try:
                self._set_pvw_status("Câmera: reconectando frames…")
            except Exception:
                pass
        except Exception:
            pass

    def _attach_capture_audio_input(self):
        """Liga entrada de áudio da placa/câmera à sessão (quando disponível)."""
        session = getattr(self, "_cam_session", None)
        if session is None:
            return
        # limpa anterior
        try:
            if getattr(self, "_cam_audio_in", None) is not None:
                try:
                    session.setAudioInput(None)
                except Exception:
                    pass
                try:
                    self._cam_audio_in.deleteLater()
                except Exception:
                    pass
                self._cam_audio_in = None
        except Exception:
            pass
        if not QT_AUDIO_IN_OK or QAudioInput is None or QMediaDevices is None:
            return
        if getattr(self, "cap_muted", False):
            return  # mute global: não anexa entrada
        idx = None
        try:
            idx = self.combo_cap_audio.currentData()
        except Exception:
            idx = None
        if idx is None:
            return
        try:
            devices = list(QMediaDevices.audioInputs() or [])
            idx = int(idx)
            if idx < 0 or idx >= len(devices):
                return
            ain = QAudioInput(devices[idx], self)
            # volume 0–1 alinhado ao slider (se a API permitir)
            try:
                vol = 0.0 if getattr(self, "cap_muted", False) else max(0.0, min(1.0, int(getattr(self, "cap_volume", 80) or 0) / 100.0))
                if hasattr(ain, "setVolume"):
                    ain.setVolume(vol)
                if hasattr(ain, "setMuted"):
                    ain.setMuted(bool(getattr(self, "cap_muted", False)))
            except Exception:
                pass
            session.setAudioInput(ain)
            self._cam_audio_in = ain
        except Exception as e:
            print("[attach audio in]", e)

    def capture_stop_camera(self):
        try:
            if self._camera is not None:
                self._camera.stop()
        except Exception:
            pass
        try:
            if self._cam_sink is not None:
                self._cam_sink.videoFrameChanged.disconnect(
                    getattr(self, "_cam_frame_cb", None)
                    or self._on_cam_frame)
        except Exception:
            pass
        try:
            self._cap_engine_bump(0)  # frame velho não vaza
        except Exception:
            pass
        try:
            if getattr(self, "_cam_session", None) is not None:
                try:
                    self._cam_session.setAudioInput(None)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            if getattr(self, "_cam_audio_in", None) is not None:
                self._cam_audio_in.deleteLater()
        except Exception:
            pass
        self._cam_audio_in = None
        self._camera = None
        self._cam_session = None
        self._cam_sink = None
        self.capture.camera_on = False
        self.capture.camera_frame = None

    def _video_frame_to_image(self, frame):
        """Converte QVideoFrame → QImage com fallbacks (várias placas HDMI/USB)."""
        if frame is None:
            return None
        try:
            if not frame.isValid():
                return None
        except Exception:
            return None
        img = None
        # 1) caminho direto
        try:
            img = frame.toImage()
            if img is not None and not img.isNull():
                return img
        except Exception:
            img = None
        # 2) mapear frame e tentar de novo
        mapped = False
        try:
            if hasattr(frame, "map") and hasattr(frame, "unmap"):
                from PySide6.QtMultimedia import QVideoFrame
                mode = getattr(QVideoFrame, "ReadOnly", 1)
                if frame.map(mode):
                    mapped = True
                    try:
                        img = frame.toImage()
                        if img is not None and not img.isNull():
                            return img
                    except Exception:
                        img = None
        except Exception:
            pass
        finally:
            if mapped:
                try:
                    frame.unmap()
                except Exception:
                    pass
        # 3) conversão de formato comum
        try:
            from PySide6.QtMultimedia import QVideoFrameFormat
            fmt = getattr(QVideoFrameFormat, "Format_RGBA8888", None) or getattr(
                QVideoFrameFormat, "Format_BGRA8888", None
            )
            if fmt is not None and hasattr(frame, "converted"):
                conv = frame.converted(fmt)
                if conv is not None and conv.isValid():
                    img = conv.toImage()
                    if img is not None and not img.isNull():
                        return img
        except Exception:
            pass
        return None

    def _on_cam_frame(self, frame):
        """Recebe frames da câmera e atualiza o PVW."""
        try:
            if getattr(self, "_cam_busy", False):
                return
            # throttle leve
            try:
                max_w, min_dt = self._cam_quality_limits()
            except Exception:
                max_w, min_dt = 1280, 0.033
            now = time.time()
            last = float(getattr(self, "_last_cam_frame_t", 0.0) or 0.0)
            if last > 0 and (now - last) < min_dt:
                return
            self._last_cam_frame_t = now
            self._cam_busy = True
            try:
                img = self._video_frame_to_image(frame)
                if img is None or img.isNull():
                    return
                try:
                    if img.width() > int(max_w):
                        img = img.scaledToWidth(int(max_w), Qt.FastTransformation)
                except Exception:
                    pass
                # cópia para não depender do buffer do driver
                try:
                    img = img.copy()
                except Exception:
                    pass
                self.capture.camera_frame = img
                self.capture.camera_on = True
                self.capture.show_camera = True
                self._last_cam_image_t = time.time()
                # invalida cache de composição e pede repaint
                try:
                    self._cap_composite_t = 0.0
                except Exception:
                    pass
                try:
                    self._request_cap_repaint()
                except Exception:
                    try:
                        if getattr(self, "preview_capture", None) is not None:
                            self.preview_capture.update()
                    except Exception:
                        pass
            finally:
                self._cam_busy = False
        except Exception:
            self._cam_busy = False


    def _limit_pixmap(self, pix, max_side=1920):
        """Reduz imagens enormes para não estourar memória/CPU na captura."""
        try:
            if pix is None or pix.isNull():
                return pix
            w, h = pix.width(), pix.height()
            if max(w, h) <= max_side:
                return pix
            return pix.scaled(
                max_side, max_side,
                Qt.KeepAspectRatio, Qt.SmoothTransformation,
            )
        except Exception:
            return pix

    def capture_load_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Galeria de imagens — Fundo IMG",
            str(Path.home()),
            "Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.gif *.tif *.tiff);;"
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;WebP (*.webp);;Todos (*.*)",
        )
        if not path:
            return
        ext = Path(path).suffix.lower()
        img_exts = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif", ".tif", ".tiff"}
        if ext not in img_exts:
            try:
                QMessageBox.warning(
                    self, "Fundo IMG",
                    "Selecione apenas imagens.\nPara vídeo use o botão «Vídeo sobre».",
                )
            except Exception:
                pass
            return
        if ext == ".gif":
            try:
                if getattr(self.capture, "bg_kind", "") in ("video", "gif"):
                    self._stop_cap_bg_media()
            except Exception:
                pass
            self._load_cap_gif(path)
            return
        # para só vídeo/gif de fundo — mantém "Vídeo sobre" se existir
        try:
            if getattr(self.capture, "bg_kind", "") in ("video", "gif"):
                self._stop_cap_bg_media()
        except Exception:
            pass
        pix = self._limit_pixmap(QPixmap(path), 1920)
        if pix.isNull():
            QMessageBox.warning(self, "Imagem", "Não foi possível carregar.")
            return
        # padroniza no canvas 1920×1080 (fit) sem estourar
        try:
            if pix.width() > CANVAS_W or pix.height() > CANVAS_H:
                pix = pix.scaled(CANVAS_W, CANVAS_H, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        except Exception:
            pass
        self.capture.image = pix
        self.capture.show_image = True
        self.capture.bg_kind = "image"
        self.capture.bg_playing = False
        self.capture.bg_path = path
        # mantém escala/posição se já havia fundo ajustado
        self.capture.video_frame = None
        self._set_pvw_status(f"Fundo · {Path(path).name} — use «Vídeo sobre» para o vídeo")
        try:
            self.preview_capture.update()
        except Exception:
            pass

    def _stop_cap_bg_media(self, destroy=True):
        """Para GIF/vídeo 1 com segurança. destroy=False só pausa (troca de arquivo)."""
        self._cap_engine_bump(1)
        self._bg_loading = False
        self._vid_busy = True
        try:
            if self._cap_movie is not None:
                try:
                    self._cap_movie.stop()
                except Exception:
                    pass
                if destroy:
                    try:
                        self._cap_movie.deleteLater()
                    except Exception:
                        pass
                    self._cap_movie = None
        except Exception:
            pass
        try:
            if self._cap_vsink is not None:
                try:
                    self._cap_vsink.videoFrameChanged.disconnect(self._on_bg_video_frame)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            if self._cap_player is not None:
                try:
                    self._cap_player.pause()
                except Exception:
                    pass
                try:
                    self._cap_player.stop()
                except Exception:
                    pass
                if destroy:
                    try:
                        self._cap_player.setSource(QUrl())
                    except Exception:
                        pass
                    try:
                        self._cap_player.deleteLater()
                    except Exception:
                        pass
                    self._cap_player = None
                    self._cap_vsink = None
        except Exception:
            pass
        if destroy:
            try:
                if self._cap_audio is not None:
                    self._cap_audio.deleteLater()
            except Exception:
                pass
            self._cap_audio = None
        try:
            self.capture.bg_playing = False
            if destroy:
                self.capture.video_frame = None
                if getattr(self.capture, "bg_kind", "") != "slideshow":
                    self.capture.bg_kind = "image"
                    self.capture.bg_path = None
        except Exception:
            pass
        self._vid_busy = False

    def _stop_cap_media2(self, destroy=True):
        self._cap_engine_bump(2)
        self._vid2_loading = False
        self._vid2_want_play = False
        self._vid2_busy = True
        try:
            if self._cap_vsink2 is not None:
                try:
                    self._cap_vsink2.videoFrameChanged.disconnect(self._on_bg_video2_frame)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            if self._cap_player2 is not None:
                try:
                    self._cap_player2.pause()
                except Exception:
                    pass
                try:
                    self._cap_player2.stop()
                except Exception:
                    pass
                if destroy:
                    try:
                        self._cap_player2.setSource(QUrl())
                    except Exception:
                        pass
                    try:
                        self._cap_player2.deleteLater()
                    except Exception:
                        pass
                    self._cap_player2 = None
                    self._cap_vsink2 = None
        except Exception:
            pass
        if destroy:
            try:
                if self._cap_audio2 is not None:
                    self._cap_audio2.deleteLater()
            except Exception:
                pass
            self._cap_audio2 = None
            try:
                self.capture.vid2_playing = False
                self.capture.vid2_path = None
                self.capture.video_frame2 = None
            except Exception:
                pass
        else:
            try:
                self.capture.vid2_playing = False
            except Exception:
                pass
        self._vid2_busy = False


    def _load_cap_gif(self, path):
        try:
            movie = QMovie(path)
            if not movie.isValid():
                pix = QPixmap(path)
                if pix.isNull():
                    QMessageBox.warning(self, "GIF", "Não foi possível carregar o GIF.")
                    return
                self.capture.image = pix
                self.capture.show_image = True
                self.capture.bg_kind = "image"
                self.capture.bg_path = path
                self._set_pvw_status(f"GIF (estático) · {Path(path).name}")
                return
            movie.jumpToFrame(0)
            try:  # GIF gigante não precisa decodificar em 4K/frame
                _sz = movie.frameRect().size()
                if _sz.width() > 1280:
                    movie.setScaledSize(QSize(
                        1280, max(1, int(_sz.height()
                                         * 1280 / _sz.width()))))
            except Exception:
                pass
            pix = movie.currentPixmap()
            if pix.isNull():
                QMessageBox.warning(self, "GIF", "GIF sem quadro inicial.")
                return
            self._cap_movie = movie
            movie.frameChanged.connect(self._on_gif_frame)
            movie.setPaused(True)
            self.capture.image = pix
            self.capture.show_image = True
            self.capture.bg_kind = "gif"
            self.capture.bg_playing = False
            self.capture.bg_path = path
            self._set_pvw_status(f"GIF em pause · {Path(path).name}")
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception as e:
            QMessageBox.warning(self, "GIF", str(e))

    def _on_gif_frame(self, *_):
        try:
            if self._cap_movie is None:
                return
            pix = self._cap_movie.currentPixmap()
            if pix is None or pix.isNull():
                return
            self.capture.image = pix
        except Exception:
            pass

    def _safe_make_player(self, path, on_frame, on_status=None):
        """Player HD: vídeo + áudio (volume), loop conforme checkbox, taxa 1.0."""
        try:
            self._cap_engine_ensure()
        except Exception:
            pass
        player = QMediaPlayer(self)
        sink = QVideoSink(self)
        player.setVideoSink(sink)
        # áudio (volume/mute)
        audio = None
        try:
            if QT_PLAYER_OK and QAudioOutput is not None:
                audio = QAudioOutput(self)
                player.setAudioOutput(audio)
                self._apply_volume_to_audio(audio)
        except Exception as e:
            print("[audio out]", e)
            audio = None
        try:
            # v1.6.2: DirectConnection — o callback só entrega o frame
            # ao motor (mailbox); conversão fora da interface.
            sink.videoFrameChanged.connect(on_frame, Qt.ConnectionType.DirectConnection)
        except Exception:
            sink.videoFrameChanged.connect(on_frame)
        try:
            self._apply_cap_video_loop(player)
        except Exception:
            pass
        try:
            player.setPlaybackRate(1.0)
        except Exception:
            pass
        try:
            player.errorOccurred.connect(lambda *a: self._cap_video_soft_recover())
        except Exception:
            try:
                player.error.connect(lambda *a: self._cap_video_soft_recover())
            except Exception:
                pass
        if on_status is not None:
            try:
                player.mediaStatusChanged.connect(on_status)
            except Exception:
                pass
        player.setSource(QUrl.fromLocalFile(str(path)))
        # v1.6.2: sem pause/setPosition aqui — quem chama dá play para
        # decodificar o 1º frame e o motor pausa ao entregá-lo.
        # guarda audio no player via atributo
        try:
            player._amp_audio = audio
        except Exception:
            pass
        return player, sink

    def _load_cap_video(self, path):
        """Carrega/troca vídeo de fundo sem travar (reutiliza player quando possível)."""
        if not QT_PLAYER_OK or QMediaPlayer is None:
            try:
                QMessageBox.warning(self, "Vídeo", "Qt Multimedia (player) não disponível.")
            except Exception:
                pass
            return
        try:
            path = str(Path(path).resolve())
        except Exception:
            path = str(path)
        if not Path(path).is_file():
            try:
                QMessageBox.warning(self, "Vídeo", "Arquivo não encontrado.")
            except Exception:
                pass
            return
        # soft stop: não destrói o player se for só troca
        try:
            self._stop_cap_bg_media(destroy=False)
        except Exception:
            pass
        self._pending_video_path = path
        self.capture.bg_kind = "video"
        self.capture.bg_path = path
        self.capture.bg_playing = False
        self.capture.show_image = True
        self._set_pvw_status(f"Carregando vídeo… {Path(path).name}")
        QTimer.singleShot(30, self._load_cap_video_deferred)

    def _load_cap_video_deferred(self):
        path = getattr(self, "_pending_video_path", None)
        if not path:
            return
        self._pending_video_path = None
        self._vid_busy = True
        self._last_vid_frame_t = 0.0
        try:
            reused = False
            if self._cap_player is not None and self._cap_vsink is not None:
                try:
                    try:
                        self._cap_vsink.videoFrameChanged.disconnect(self._on_bg_video_frame)
                    except Exception:
                        pass
                    try:
                        self._cap_player.pause()
                    except Exception:
                        pass
                    try:
                        self._cap_player.setSource(QUrl.fromLocalFile(path))
                    except Exception:
                        try:
                            self._cap_player.stop()
                            self._cap_player.setSource(QUrl.fromLocalFile(path))
                        except Exception:
                            raise
                    try:
                        self._apply_cap_video_loop(self._cap_player)
                    except Exception:
                        pass
                    try:
                        self._cap_player.setPlaybackRate(1.0)
                    except Exception:
                        pass
                    try:
                        self._cap_vsink.videoFrameChanged.connect(
                            self._on_bg_video_frame, Qt.ConnectionType.DirectConnection
                        )
                    except Exception:
                        self._cap_vsink.videoFrameChanged.connect(self._on_bg_video_frame)
                    reused = True
                except Exception:
                    reused = False
                    try:
                        self._stop_cap_bg_media(destroy=True)
                    except Exception:
                        pass
            if not reused:
                player, sink = self._safe_make_player(
                    path, self._on_bg_video_frame, self._on_cap_player_status
                )
                self._cap_player = player
                self._cap_vsink = sink
                self._cap_audio = None
            self.capture.bg_kind = "video"
            self.capture.bg_path = path
            self.capture.bg_playing = False
            self.capture.show_image = True
            try:
                self._apply_cap_video_loop(self._cap_player)
            except Exception:
                pass
            try:
                self._apply_volume_all()
            except Exception:
                pass
            # não zera o último frame até chegar o novo (evita flash/trava visual)
            # v1.6.2: play p/ decodificar o 1º frame; o motor pausa ao
            # entregá-lo (se o usuário não der play antes)
            self._bg_loading = True
            self._bg_heavy_warned = False
            try:
                self._cap_player.play()
            except Exception:
                pass
            self._set_pvw_status(f"Carregando vídeo… {Path(path).name}")
            try:
                QTimer.singleShot(400, self._update_vidq_total_label)
                QTimer.singleShot(1500, self._update_vidq_total_label)
            except Exception:
                pass
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception as e:
            try:
                self._stop_cap_bg_media(destroy=True)
            except Exception:
                pass
            try:
                self.capture.bg_kind = "image"
            except Exception:
                pass
            self._set_pvw_status("Falha ao abrir vídeo")
            try:
                QMessageBox.warning(
                    self, "Vídeo",
                    "Não foi possível abrir o vídeo (app continua aberto):\n"
                    + str(e)
                    + "\n\nDica: use MP4 (H.264).",
                )
            except Exception:
                pass
        finally:
            self._vid_busy = False

    def _on_cap_player_status(self, status):
        """Fim do vídeo de fundo: loop ON → reinicia; OFF → para de verdade."""
        try:
            pl = getattr(self, "_cap_player", None)
            if pl is None:
                return
            end = getattr(QMediaPlayer.MediaStatus, "EndOfMedia", None)
            if status != end:
                return
            loop = self._loop_enabled()
            self.bg_video_loop = loop
            if loop:
                try:
                    self._force_player_loops(pl, True)
                    pl.setPosition(0)
                    pl.play()
                    self.capture.bg_playing = True
                except Exception:
                    try:
                        path = getattr(self.capture, "bg_path", None)
                        if path:
                            pl.setSource(QUrl.fromLocalFile(str(path)))
                            self._force_player_loops(pl, True)
                            pl.setPosition(0)
                            pl.play()
                            self.capture.bg_playing = True
                    except Exception:
                        pass
            else:
                self.capture.bg_playing = False
                try:
                    self._force_player_loops(pl, False)
                    pl.pause()
                    # trava no último frame
                    try:
                        dur = int(pl.duration() or 0)
                        if dur > 0:
                            pl.setPosition(max(0, dur - 40))
                    except Exception:
                        pass
                except Exception:
                    pass
                try:
                    self._set_pvw_status("Vídeo finalizado (loop off)")
                except Exception:
                    pass
                try:
                    self.preview_capture.update()
                except Exception:
                    pass
        except Exception:
            pass


    def _capture_media_load(self):
        """0=leve … 5+=pesado (mídia + saídas + slideshow).

        v1.7.3: cache de 100 ms — era recalculado a cada paint/tick
        de PVW, telão e composto (dezenas de vezes por segundo).
        """
        _now = time.time()
        _c = getattr(self, "_cap_load_cache", None)
        if _c is not None and _now - _c[0] < 0.1:
            return _c[1]
        load = self._capture_media_load_uncached()
        self._cap_load_cache = (_now, load)
        return load

    def _capture_media_load_uncached(self):
        load = 0.0
        try:
            if getattr(self.capture, "camera_on", False):
                load += 1.2
        except Exception:
            pass
        try:
            kind = getattr(self.capture, "bg_kind", "") or ""
            if kind == "video" and getattr(self.capture, "bg_playing", False):
                load += 1.2
            elif kind == "video":
                load += 0.5
            elif kind == "slideshow" and getattr(self.capture, "slide_running", False):
                load += 0.8
            elif kind == "gif":
                load += 0.6
        except Exception:
            pass
        try:
            if getattr(self.capture, "vid2_playing", False) or (
                getattr(self, "_cap_player2", None) is not None
                and getattr(self.capture, "show_image2", False)
            ):
                load += 1.2
        except Exception:
            pass
        try:
            if getattr(self.capture, "image", None) is not None:
                load += 0.3
            if getattr(self.capture, "image2", None) is not None:
                load += 0.3
        except Exception:
            pass
        try:
            # o mosaico entra na carga (freia o resto da cena)
            if getattr(self.capture, "mosaic_on", False):
                load += 0.4
                load += 1.0 * sum(
                    1 for x in (getattr(self.capture, "mosaic_playing", [])
                                or []) if x)
        except Exception:
            pass
        try:
            n_out = len(getattr(self, "capture_outputs", {}) or {})
            if n_out:
                load += 0.6 * n_out
        except Exception:
            pass
        return float(load)

    def _cap_live(self):
        """Mídia ao vivo no Monitor B (vídeo/câmera/mosaico tocando)."""
        st = getattr(self, "capture", None)
        if st is None:
            return False
        return bool(
            getattr(st, "mosaic_on", False)
            or getattr(st, "camera_on", False)
            or getattr(st, "bg_playing", False)
            or getattr(st, "vid2_playing", False)
            or (getattr(st, "bg_kind", "") == "gif"
                and getattr(st, "bg_playing", False)))

    def _cap_composite_signature(self):
        """Assinatura barata da cena: muda só quando algo visual muda.

        v1.7.3: PVW/telão/composto só trabalham com assinatura nova
        (frame novo, overlay, posição, cor…) — antes os timers de
        33 ms redesenhavam/recompunham mesmo sem nada novo, e o
        composto 1920x1080 com suavização rodava ~30x/s na GUI.
        """
        st = self.capture
        try:
            crono = self.crono_text_cap() if st.overlay_crono else ""
        except Exception:
            crono = ""
        try:
            clock = self.clock_text() if st.overlay_clock else ""
        except Exception:
            clock = ""
        return (
            id(getattr(st, "mosaic_canvas", None)),
            id(getattr(st, "camera_frame", None)),
            id(getattr(st, "video_frame", None)),
            id(getattr(st, "video_frame2", None)),
            id(getattr(st, "image", None)),
            id(getattr(st, "image2", None)),
            id(getattr(st, "slide_frame", None)),
            bool(getattr(st, "mosaic_on", False)),
            bool(getattr(st, "camera_on", False)),
            bool(getattr(st, "show_camera", True)),
            bool(getattr(st, "show_image", True)),
            bool(getattr(st, "show_image2", True)),
            str(getattr(st, "bg_kind", "") or ""),
            round(float(getattr(st, "bg_scale", 1.0) or 1.0), 3),
            tuple(getattr(st, "bg_pos", (0.5, 0.5)) or ()),
            round(float(getattr(st, "media_scale", 1.0) or 1.0), 3),
            tuple(getattr(st, "media_pos", (0.5, 0.5)) or ()),
            str(getattr(st, "cam_shape", "") or ""),
            round(float(getattr(st, "vid2_scale", 0.4) or 0.4), 3),
            tuple(getattr(st, "vid2_pos", (0.8, 0.75)) or ()),
            str(getattr(st, "vid2_shape", "") or ""),
            crono, clock,
            bool(getattr(st, "overlay_crono", False)),
            bool(getattr(st, "overlay_clock", False)),
            getattr(self, "font_crono_cap", 0),
            getattr(self, "font_clock_cap", 0),
            tuple(getattr(self, "pos_crono_cap", ()) or ()),
            tuple(getattr(self, "pos_clock_cap", ()) or ()),
            str(getattr(self, "color_crono_cap", "") or ""),
            str(getattr(self, "color_clock_cap", "") or ""),
            bool(getattr(self, "expired_cap_active", False)),
            bool(getattr(self, "footer_cap_active", False)),
            int(getattr(getattr(self, "_gpu_hub", None),
                        "total_seq", 0) or 0),
            bool(self._gpu_is_active())
            if hasattr(self, "_gpu_user_enabled") else False,
            tuple(getattr(st, "mosaic_order", ()) or ()),
            tuple(getattr(st, "mosaic_visible", ()) or ()),
            str(getattr(st, "mosaic_fit", "") or ""),
            id(getattr(st, "mosaic_panel_tile", None)),
            str(getattr(self, "footer_cap_text", "") or ""),
            int(getattr(self, "footer_cap_font", 0) or 0),
            tuple(getattr(self, "pos_footer_cap", ()) or ()),
            str(getattr(st, "bg_color", "") or ""),
        )

    def _cap_needs_present(self, widget):
        """Timer de PVW/telão: só redesenha com cena nova (v1.7.3).

        Rede de segurança de 500 ms p/ relógio/overlay/animações que
        não passam pela assinatura.
        """
        try:
            if getattr(widget, "_seen_cap_sig", None) != \
                    self._cap_composite_signature():
                return True
            return (time.time()
                    - float(getattr(widget, "_last_cap_paint_t", 0.0)
                            or 0.0)) > 0.5
        except Exception:
            return True

    def _cap_overlay_layer(self, tw, th):
        """Overlay (cronômetro/relógio/rodapé) CACHEADO (v1.7.4).

        Texto só re-renderiza quando muda (1x/s no cronômetro);
        por frame é só um drawImage 1:1 da camada pronta. Antes o
        texto era desenhado de novo em todo composto (60x/s em
        produção máxima). Retorna None se não há overlay."""
        st = self.capture
        try:
            crono = self.crono_text_cap() if st.overlay_crono else ""
        except Exception:
            crono = ""
        try:
            clock = self.clock_text() if st.overlay_clock else ""
        except Exception:
            clock = ""
        footer = ""
        if getattr(self, "footer_cap_active", False):
            footer = (getattr(self, "footer_cap_text", "") or "").strip()
        if not crono and not clock and not footer:
            return None
        col = getattr(self, "color_crono_cap", "#00FFCC")
        try:
            col = self._effective_crono_color_cap()
        except Exception:
            pass
        if getattr(self, "expired_cap_active", False):
            col = "#FF3333"
        key = (tw, th, crono, clock, footer, str(col),
               str(getattr(self, "color_clock_cap", "")),
               getattr(self, "font_crono_cap", 0),
               getattr(self, "font_clock_cap", 0),
               tuple(getattr(self, "pos_crono_cap", ()) or ()),
               tuple(getattr(self, "pos_clock_cap", ()) or ()),
               int(getattr(self, "footer_cap_font", 0) or 0),
               tuple(getattr(self, "pos_footer_cap", ()) or ()),
               str(getattr(self, "footer_cap_color", "") or ""))
        if getattr(self, "_overlay_layer_key", None) == key:
            return getattr(self, "_overlay_layer_img", None)
        img = QImage(tw, th, QImage.Format_RGBA8888_Premultiplied)
        img.fill(Qt.transparent)
        k = tw / float(CANVAS_W)
        ip = QPainter(img)
        try:
            if crono:
                draw_overlay_text_1080(
                    ip, crono, col,
                    max(12, int(getattr(self, "font_crono_cap", 140) * k)),
                    getattr(self, "pos_crono_cap", (0.5, 0.42))[0],
                    getattr(self, "pos_crono_cap", (0.5, 0.42))[1], tw, th)
            if clock:
                draw_overlay_text_1080(
                    ip, clock, getattr(self, "color_clock_cap", "#FFFFFF"),
                    max(12, int(getattr(self, "font_clock_cap", 72) * k)),
                    getattr(self, "pos_clock_cap", (0.5, 0.68))[0],
                    getattr(self, "pos_clock_cap", (0.5, 0.68))[1], tw, th)
            if footer:
                draw_overlay_text_1080(
                    ip, footer,
                    getattr(self, "footer_cap_color", "#FFFFFF"),
                    max(12, int(int(getattr(self, "footer_cap_font", 42)
                                    or 42) * k)),
                    float(self.pos_footer_cap[0]),
                    float(self.pos_footer_cap[1]), tw, th,
                    family=getattr(self, "footer_cap_family", "Segoe UI"),
                    bold=bool(getattr(self, "footer_cap_bold", True)),
                    italic=bool(getattr(self, "footer_cap_italic", False)),
                    underline=bool(getattr(self, "footer_cap_underline",
                                           False)),
                    align=str(getattr(self, "footer_cap_align", "center")
                              or "center"))
        finally:
            ip.end()
        self._overlay_layer_key = key
        self._overlay_layer_img = img
        return img

    def _get_capture_composite_frame(self):
        """Composto da cena reutilizado por PVW e telões.

        v1.7.3: ao vivo compõe em 1280x720 (mosaico: 1278x720 como
        antes) sem suavização — o telão amplia 1x na apresentação;
        cena estática segue 1920x1080 com suavização (qualidade
        onde não há custo por frame). Cache por assinatura: sem
        mudança visual, devolve o mesmo buffer (custo zero).
        """
        try:
            now = time.time()
            mosaic_on = bool(getattr(self.capture, "mosaic_on", False))
            live = self._cap_live()
            sig = self._cap_composite_signature()
            cached = getattr(self, "_cap_composite_img", None)
            last_t = float(getattr(self, "_cap_composite_t", 0.0) or 0.0)
            if (cached is not None and not cached.isNull()
                    and sig == getattr(self, "_cap_composite_sig", None)
                    and (now - last_t) < 0.5):
                return cached
            if getattr(self, "_paint_cap_busy", False):
                return cached
            _t0 = time.perf_counter()
            # v1.7.4 caminho rápido do mosaico: canvas do motor
            # direto 1:1 + overlay cacheado (sem escala raster
            # 1278->1920->1278 nem texto por frame na GUI). Sem
            # overlay, o próprio canvas é o composto (zero cópia).
            if mosaic_on:
                _canvas = getattr(self.capture, "mosaic_canvas", None)
                _frames = list(getattr(self.capture, "mosaic_frames",
                                       []) or [])
                _paths = list(getattr(self.capture, "mosaic_paths",
                                      []) or [])
                _ready = (_canvas is not None and not _canvas.isNull()
                          and all((not _paths[i]) or
                                  (_frames[i] is not None
                                   and not _frames[i].isNull())
                                  for i in range(min(2, len(_paths)))))
                if _ready:
                    tw, th = _canvas.width(), _canvas.height()
                    _ov = self._cap_overlay_layer(tw, th)
                    if _ov is None:
                        self._cap_composite_img = _canvas
                        self._cap_composite_t = now
                        self._cap_composite_sig = sig
                        self._note_gui_ms(_t0)
                        return _canvas
                    buffers = getattr(self, "_cap_composite_buffers",
                                      None)
                    if buffers is None:
                        buffers = self._cap_composite_buffers = {}
                    img = buffers.get((tw, th))
                    if img is None or img.isNull():
                        img = QImage(tw, th, QImage.Format_RGB32)
                        img.setDevicePixelRatio(1.0)
                        buffers[(tw, th)] = img
                    ip = QPainter(img)
                    try:
                        ip.setRenderHint(
                            QPainter.SmoothPixmapTransform, False)
                        ip.drawImage(0, 0, _canvas)
                        ip.drawImage(0, 0, _ov)
                    finally:
                        ip.end()
                    self._cap_composite_img = img
                    self._cap_composite_t = now
                    self._cap_composite_sig = sig
                    self._note_gui_ms(_t0)
                    return img
            if mosaic_on:
                _eng = getattr(self, "_mosaic_engine", None)
                tw, th = (_eng.canvas_size() if _eng is not None
                          else (MOSAIC_CANVAS_W, MOSAIC_CANVAS_H))
            elif live:
                tw, th = 1280, 720
            else:
                tw, th = CANVAS_W, CANVAS_H
            buffers = getattr(self, "_cap_composite_buffers", None)
            if buffers is None:
                buffers = self._cap_composite_buffers = {}
            img = buffers.get((tw, th))
            if img is None or img.isNull():
                img = QImage(tw, th, QImage.Format_ARGB32_Premultiplied)
                img.setDevicePixelRatio(1.0)
                buffers[(tw, th)] = img
            if not mosaic_on:
                img.fill(Qt.black)
            ip = QPainter(img)
            try:
                ip.setRenderHint(QPainter.SmoothPixmapTransform,
                                 not live)
                ip.setRenderHint(QPainter.Antialiasing, not live)
                if tw != CANVAS_W:
                    ip.scale(tw / float(CANVAS_W), th / float(CANVAS_H))
                self.paint_capture_scene(ip, CANVAS_W, CANVAS_H)
            finally:
                ip.end()
            self._cap_composite_img = img
            self._cap_composite_t = now
            self._cap_composite_sig = sig
            self._note_gui_ms(_t0)
            return img
        except Exception:
            return getattr(self, "_cap_composite_img", None)

    def _note_gui_ms(self, t0):
        try:
            lst = getattr(self, "_gui_composite_ms", None)
            if lst is None:
                lst = self._gui_composite_ms = []
            lst.append((time.perf_counter() - t0) * 1000)
            if len(lst) > 240:
                del lst[:120]
        except Exception:
            pass

    def _video_quality_limits(self):
        """Equilíbrio fluido: prioriza fluidez nas entradas de vídeo do Painel B."""
        load = self._capture_media_load()
        if load >= 4.0:
            return 1280, 0.040, Qt.FastTransformation   # ~25 fps
        if load >= 3.0:
            return 1600, 0.033, Qt.FastTransformation   # ~30 fps
        if load >= 2.0:
            return 1920, 0.028, Qt.SmoothTransformation # ~36 fps
        return 1920, 0.022, Qt.SmoothTransformation     # ~45 fps

    def _cam_quality_limits(self):
        """Câmera: reduz resolução sob carga para não competir com vídeos."""
        load = self._capture_media_load()
        if load >= 3.5:
            return 960, 0.045    # ~22 fps
        if load >= 2.5:
            return 1280, 0.033   # ~30 fps
        if load >= 1.5:
            return 1600, 0.028   # ~36 fps
        return 1920, 0.025       # ~40 fps

    def _request_cap_repaint(self):
        """Atualiza PVW/telão da captura sem enfileirar dezenas de paints."""
        try:
            now = time.time()
            last = float(getattr(self, "_last_cap_repaint_t", 0.0) or 0.0)
            if now - last < 0.016:  # máx ~60 pedidos/s
                return
            self._last_cap_repaint_t = now
        except Exception:
            pass
        # v1.8.0: GPU ativa = atualiza as superfícies OpenGL
        # (telão prioridade; PVW meia taxa com telão aberto)
        if self._gpu_is_active():
            try:
                outs = list(getattr(self, "capture_outputs",
                                    {}).values())
                for w in outs:
                    gl = _gpu_sync_geometry(w, "output")
                    if gl is not None and gl.isVisible():
                        gl.update()
                    else:
                        w.update()
                pv = getattr(self, "preview_capture", None)
                if pv is not None:
                    if outs:
                        self._gpu_pvw_half = not getattr(
                            self, "_gpu_pvw_half", False)
                        if self._gpu_pvw_half:
                            return
                    gl = _gpu_sync_geometry(pv, "pvw")
                    if gl is not None and gl.isVisible():
                        gl.update()
                    else:
                        pv.update()
            except Exception:
                pass
            return
        try:
            if hasattr(self, "preview_capture") and self.preview_capture is not None:
                self.preview_capture.update()
        except Exception:
            pass
        try:
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    # ===== v1.6.2: motor de frames da captura (fundo + fila) =====
    def _cap_engine_ensure(self):
        """Cria (uma vez) o motor + thread própria dos frames."""
        if getattr(self, "_cap_engine", None) is not None:
            return self._cap_engine
        engine = _CapFrameEngine()
        thread = QThread(self)
        engine.moveToThread(thread)
        engine.frame_ready.connect(self._cap_engine_frame)
        thread.started.connect(engine.start)
        # sincroniza gerações já invalidadas antes do motor existir
        try:
            engine._gen = dict(self._cap_gen)
        except Exception:
            pass
        self._cap_engine = engine
        self._cap_thread = thread
        thread.start(QThread.Priority.HighPriority)
        return engine

    def _cap_engine_stop(self):
        try:
            if getattr(self, "_cap_engine", None) is not None:
                from PySide6.QtCore import QMetaObject
                QMetaObject.invokeMethod(
                    self._cap_engine, "stop",
                    Qt.ConnectionType.QueuedConnection)
            if getattr(self, "_cap_thread", None) is not None:
                self._cap_thread.quit()
                self._cap_thread.wait(1500)
        except Exception:
            pass
        self._cap_engine = None
        self._cap_thread = None

    def _cap_engine_bump(self, slot):
        """Invalida frames do vídeo anterior do slot (troca/limpeza)."""
        try:
            if getattr(self, "_gpu_hub", None) is not None:
                self._gpu_hub.clear(f"cap{slot}")
            self._gpu_seen_gen.pop(f"cap{slot}", None)
        except Exception:
            pass
        try:
            eng = self._cap_engine_ensure()
            self._cap_gen[slot] = eng.bump_gen(slot)
        except Exception:
            try:
                self._cap_gen[slot] = self._cap_gen.get(slot, 0) + 1
            except Exception:
                pass

    def _ingest_video_frame(self, frame, slot):
        """Callback do sink (thread do backend): só entrega ao motor.

        Nenhuma conversão/desenho aqui — custo de microssegundos.
        """
        try:
            eng = getattr(self, "_cap_engine", None)
            # v1.8.0: GPU ativa = câmera/fundo/vídeo-sobre direto
            # p/ textura; CPU quente com 1 frame/2 s p/ fallback.
            if self._gpu_is_active():
                if self._gpu_submit(f"cap{slot}", frame,
                                    gen=int(self._cap_gen.get(
                                        slot, 0) or 0)):
                    if eng is not None:
                        self._gpu_warm_cpu(
                            f"cap{slot}", frame,
                            lambda fr, slot=slot:
                                eng.submit_frame(slot, fr))
                    return
            if eng is not None:
                eng.submit_frame(slot, frame)
        except Exception:
            pass

    def _cap_engine_frame(self, slot, img, gen, sw, sh):
        """Frame convertido pelo motor (thread da GUI): guarda e exibe."""
        try:
            if gen != self._cap_gen.get(slot, 0):
                return  # frame do vídeo anterior, já trocado/removido
            if img is None or img.isNull():
                return
            if slot == 0:
                # v1.7.2: frame da câmera convertido no motor
                self.capture.camera_frame = img
                self.capture.camera_on = True
                self.capture.show_camera = True
                self._last_cam_frame_t = time.time()
                self._last_cam_image_t = time.time()
            elif slot == 1:
                self.capture.video_frame = img
                self.capture.show_image = True
                if getattr(self, "_bg_loading", False):
                    self._bg_loading = False
                    if not getattr(self.capture, "bg_playing", False):
                        try:
                            if self._cap_player is not None:
                                self._cap_player.pause()
                        except Exception:
                            pass
                        self._set_pvw_status(
                            "Vídeo pronto · "
                            f"{Path(str(self.capture.bg_path or '')).name} "
                            "(pause) · clique=play · scroll=tamanho")
                if (max(sw, sh) > 1920
                        and not getattr(self, "_bg_heavy_warned", False)):
                    self._bg_heavy_warned = True
                    self._set_pvw_status(
                        f"Vídeo de fundo é pesado ({sw}x{sh}) — o motor "
                        "limita o ritmo para não travar")
            else:
                self.capture.video_frame2 = img
                self.capture.show_image2 = True
                if getattr(self, "_vid2_loading", False):
                    self._vid2_loading = False
                    want_play = bool(getattr(self, "_vid2_want_play", False))
                    self._vid2_want_play = False
                    pl = getattr(self, "_cap_player2", None)
                    if want_play:
                        try:
                            if pl is not None:
                                pl.play()
                            self.capture.vid2_playing = True
                        except Exception:
                            pass
                    else:
                        # 1º frame na tela: pausa nele (sem seek, sem
                        # tela preta, sem esperar 40 ms no escuro)
                        try:
                            if pl is not None:
                                pl.pause()
                        except Exception:
                            pass
                        self.capture.vid2_playing = False
                    self._vidq_refresh_label()
                if (max(sw, sh) > 1920
                        and not getattr(self, "_vid2_heavy_warned", False)):
                    self._vid2_heavy_warned = True
                    self._set_pvw_status(
                        f"Vídeo da fila é pesado ({sw}x{sh}) — o motor "
                        "limita o ritmo para não travar")
            self._request_cap_repaint()
        except Exception:
            pass

    def _on_bg_video_frame(self, frame):
        self._ingest_video_frame(frame, 1)

    def _on_bg_video2_frame(self, frame):
        self._ingest_video_frame(frame, 2)

    def _toggle_cap_bg_play(self):
        """Compat: atalho antigo = play/pause só da mídia 1."""
        self._toggle_video1_play()

    def _toggle_video1_play(self):
        """Play/pause independente do vídeo/GIF de fundo (Mídia 1)."""
        kind = str(getattr(self.capture, "bg_kind", "image") or "image")
        if kind == "gif" and self._cap_movie is not None:
            playing = not bool(self.capture.bg_playing)
            self.capture.bg_playing = playing
            try:
                if playing:
                    self._cap_movie.start()
                    self._cap_movie.setPaused(False)
                else:
                    self._cap_movie.setPaused(True)
            except Exception:
                pass
            self._set_pvw_status("Mídia 1 GIF ▶" if playing else "Mídia 1 GIF ⏸")
            try:
                self.preview_capture.update()
            except Exception:
                pass
            return
        if kind == "video" and self._cap_player is not None:
            playing = not bool(self.capture.bg_playing)
            self.capture.bg_playing = playing
            try:
                if playing:
                    try:
                        self._apply_cap_video_loop(self._cap_player)
                    except Exception:
                        pass
                    try:
                        self._apply_volume_all()
                    except Exception:
                        pass
                    try:
                        self._cap_player.setPlaybackRate(1.0)
                    except Exception:
                        pass
                    # se estiver no fim, recomeça para não “travar” no último frame
                    try:
                        dur = int(self._cap_player.duration() or 0)
                        pos = int(self._cap_player.position() or 0)
                        if dur > 0 and pos >= max(0, dur - 120):
                            self._cap_player.setPosition(0)
                    except Exception:
                        pass
                    self._cap_player.play()
                else:
                    self._cap_player.pause()
            except Exception:
                pass
            self._set_pvw_status("Mídia 1 ▶" if playing else "Mídia 1 ⏸")
            try:
                self.preview_capture.update()
            except Exception:
                pass

    def _toggle_video2_play(self):
        """Play/pause independente do 2º vídeo (Mídia 2)."""
        if self._cap_player2 is None:
            self._set_pvw_status("Mídia 2: nenhum vídeo")
            return
        playing = not bool(getattr(self.capture, "vid2_playing", False))
        self.capture.vid2_playing = playing
        try:
            if playing:
                self._cap_player2.play()
            else:
                self._cap_player2.pause()
        except Exception:
            pass
        self._set_pvw_status("Mídia 2 ▶" if playing else "Mídia 2 ⏸")
        try:
            self.preview_capture.update()
        except Exception:
            pass


    # ===== v1.6.0: MOSAICO de 2 vídeos com MOTOR dedicado ==============
    # Ferramenta ADICIONAL e INDEPENDENTE: 2 vídeos ao mesmo tempo em
    # faixas verticais lado a lado (esquerda/direita) na cena do
    # Monitor B; a saída da captura mostra o mesmo mosaico e os
    # overlays existentes (cronômetro/relógio/texto) vão por cima.
    # Desligado, o Monitor B funciona exatamente como antes — nenhuma
    # configuração de câmera/fundo/vídeo-sobre é apagada ou alterada.
    # Conversão/composição rodam no _MosaicEngine (thread própria);
    # a GUI só desenha o canvas pronto + overlays.

    def _mosaic_normalize_state(self):
        """Migração segura v1.5.x (3 vídeos) / v1.6.0 (2 vídeos).

        Estado antigo com 3 vídeos: mantém os 2 primeiros e descarta
        o terceiro sem crash; listas curtas são completadas. Campos
        do 3º espaço (v1.6.1) ganham padrão/validação se faltarem.
        """
        stage = getattr(self, "capture", None)
        if stage is None:
            return
        def _fix(name, fill):
            v = list(getattr(stage, name, []) or [])
            v = (v + [fill] * MOSAIC_LANES)[:MOSAIC_LANES]
            setattr(stage, name, v)
        _fix("mosaic_paths", None)
        _fix("mosaic_frames", None)
        _fix("mosaic_errors", "")
        _fix("mosaic_playing", False)
        _fix("mosaic_heavy", False)
        # v1.6.4: volume/mudo por faixa; estado antigo tinha um
        # volume/mudo geral (mosaic_volume/mosaic_muted) — migra
        # para as duas faixas, que daí em diante são independentes.
        if not hasattr(stage, "mosaic_volumes"):
            _v = getattr(stage, "mosaic_volume", 80)
            stage.mosaic_volumes = [_v, _v]
        if not hasattr(stage, "mosaic_muteds"):
            _m = bool(getattr(stage, "mosaic_muted", True))
            stage.mosaic_muteds = [_m, _m]
        _fix("mosaic_volumes", 80)
        _fix("mosaic_muteds", True)
        stage.mosaic_volumes = [
            max(0, min(100, int(v or 0))) for v in stage.mosaic_volumes]
        stage.mosaic_muteds = [bool(m) for m in stage.mosaic_muteds]
        for name in ("_mosaic_players", "_mosaic_sinks", "_mosaic_audios",
                     "_mosaic_load_seq", "_mosaic_heavy_warned",
                     "_mosaic_lane_gen"):
            v = list(getattr(self, name, []) or [])
            fill = 0 if name in ("_mosaic_load_seq", "_mosaic_lane_gen") else (
                False if name == "_mosaic_heavy_warned" else None)
            setattr(self, name, (v + [fill] * MOSAIC_LANES)[:MOSAIC_LANES])
        # v1.6.1: 3º espaço — padrão e validação (estado antigo não tem)
        _defaults = {
            "mosaic_panel_path": None, "mosaic_panel_image": None,
            "mosaic_panel_bg": QColor(16, 24, 48),
            "mosaic_panel_text": "",
            "mosaic_panel_text_color": QColor(255, 255, 255),
            "mosaic_panel_font": 54, "mosaic_panel_align": "middle",
            "mosaic_panel_fit": "crop", "mosaic_panel_base": None,
            "mosaic_panel_tile": None, "mosaic_panel_error": "",
            "mosaic_panel_base_renders": 0,
            "mosaic_panel_text_renders": 0,
        }
        for _k, _v in _defaults.items():
            if not hasattr(stage, _k):
                setattr(stage, _k, _v)
        for _k in ("mosaic_panel_bg", "mosaic_panel_text_color"):
            _c = QColor(getattr(stage, _k))
            setattr(stage, _k, _c if _c.isValid() else _defaults[_k])
        try:
            stage.mosaic_panel_font = max(
                16, min(180, int(stage.mosaic_panel_font or 54)))
        except Exception:
            stage.mosaic_panel_font = 54
        if stage.mosaic_panel_align not in ("top", "middle", "bottom"):
            stage.mosaic_panel_align = "middle"
        if stage.mosaic_panel_fit not in ("crop", "fit"):
            stage.mosaic_panel_fit = "crop"
        stage.mosaic_panel_text = str(stage.mosaic_panel_text or "")
        # v1.7.0: fila/posição/visibilidade/fotos — padrão e
        # validação (estado antigo não tem; degenerado corrige)
        if not hasattr(stage, "mosaic_queues"):
            stage.mosaic_queues = [
                [stage.mosaic_paths[0]] if stage.mosaic_paths[0] else [],
                [stage.mosaic_paths[1]] if stage.mosaic_paths[1] else []]
        _qs = []
        for _i in range(MOSAIC_LANES):
            _q = []
            try:
                _raw = stage.mosaic_queues[_i]
            except Exception:
                _raw = []
            for _x in (_raw or []):
                if _x and str(_x) not in _q:
                    _q.append(str(_x))
            if stage.mosaic_paths[_i] and str(stage.mosaic_paths[_i]) not in _q:
                _q.insert(0, str(stage.mosaic_paths[_i]))
            _qs.append(_q)
        stage.mosaic_queues = _qs
        _fix("mosaic_queue_index", 0)
        stage.mosaic_queue_index = [
            max(0, min(max(0, len(stage.mosaic_queues[_i]) - 1),
                       int(stage.mosaic_queue_index[_i] or 0)))
            if stage.mosaic_queues[_i] else 0
            for _i in range(MOSAIC_LANES)]
        _fix("mosaic_queue_modes", "one")
        stage.mosaic_queue_modes = [
            m if m in ("one", "queue_loop", "queue_once") else "one"
            for m in stage.mosaic_queue_modes]
        _ord = getattr(stage, "mosaic_order", [0, 1, 2])
        try:
            _ord = [int(x) for x in _ord]
        except Exception:
            _ord = [0, 1, 2]
        stage.mosaic_order = _ord if sorted(_ord) == [0, 1, 2] else [0, 1, 2]
        _vis = [bool(v) for v in
                (list(getattr(stage, "mosaic_visible", []) or [])
                 + [True] * 3)[:3]]
        if not any(_vis):
            _vis[stage.mosaic_order[0]] = True
        stage.mosaic_visible = _vis
        if not hasattr(stage, "mosaic_space_w"):
            stage.mosaic_space_w = [MOSAIC_LANE_W] * MOSAIC_SPACES
        _pp = []
        for _x in (getattr(stage, "mosaic_panel_paths", []) or []):
            if _x and str(_x) not in _pp:
                _pp.append(str(_x))
        if (getattr(stage, "mosaic_panel_path", None)
                and str(stage.mosaic_panel_path) not in _pp):
            _pp.insert(0, str(stage.mosaic_panel_path))
        stage.mosaic_panel_paths = _pp
        try:
            stage.mosaic_panel_index = max(
                0, min(max(0, len(_pp) - 1),
                       int(getattr(stage, "mosaic_panel_index", 0) or 0)))
        except Exception:
            stage.mosaic_panel_index = 0
        try:
            stage.mosaic_panel_interval = max(
                1, min(10, int(getattr(
                    stage, "mosaic_panel_interval", 5) or 5)))
        except Exception:
            stage.mosaic_panel_interval = 5
        stage.mosaic_panel_playing = bool(
            getattr(stage, "mosaic_panel_playing", True))

    # ===== v1.8.0: MOTOR GPU do Monitor B ============================
    # PVW/telão apresentam a cena em OpenGL (texturas YUV + shader);
    # o motor CPU segue como reserva automática (ver _gpu_fallback).

    def _gpu_init_state(self):
        self._gpu_hub = _GpuFrameHub()
        self._gpu_user_enabled = _gpu_default_enabled()
        self._gpu_failed = False
        self._gpu_fail_reason = ""
        self._gpu_attempt_t = 0.0
        self._gpu_seen_gen = {}
        self._gpu_warm_t = {}
        self._gpu_last_signal_t = 0.0
        self._gpu_black_checks = 0
        self._gpu_stall_checks = 0
        self._gpu_last_present = -1
        self._gpu_text_cache = {}
        try:
            self._gpu_frame_signal.connect(self._gpu_on_frame_signal)
            self._gpu_first_signal.connect(self._gpu_on_first_frame)
        except Exception:
            pass

    def _gpu_is_active(self):
        return bool(GPU_WIDGET_OK
                    and getattr(self, "_gpu_user_enabled", False)
                    and not getattr(self, "_gpu_failed", False))

    def _gpu_owners(self):
        owners = []
        pv = getattr(self, "preview_capture", None)
        if pv is not None:
            owners.append((pv, "pvw"))
        for w in list(getattr(self, "capture_outputs", {}).values()):
            owners.append((w, "output"))
        return owners

    def _gpu_apply_mode(self):
        """Mostra/esconde as superfícies GPU conforme o motor atual."""
        active = self._gpu_is_active()
        if active and not self._gpu_attempt_t:
            self._gpu_attempt_t = time.time()
        for owner, kind in self._gpu_owners():
            gl = _gpu_attach(owner, self, kind)
            if gl is None:
                continue
            _gpu_sync_geometry(owner, kind)
            try:
                if active:
                    gl.show()
                    gl.raise_()
                    gl.update()
                else:
                    gl.hide()
                    owner.update()
            except Exception:
                pass
        if active:
            # GPU não degrada resolução: adaptativo CPU desligado
            try:
                if int(getattr(self, "_prod_level", 0) or 0):
                    self._apply_prod_level(0)
            except Exception:
                pass

    def _gpu_set_enabled(self, on, save=True):
        on = bool(on and GPU_WIDGET_OK)
        self._gpu_user_enabled = on
        if on:
            # religar = nova tentativa (limpa falha anterior)
            self._gpu_failed = False
            self._gpu_fail_reason = ""
            self._gpu_attempt_t = time.time()
            self._gpu_black_checks = 0
            self._gpu_stall_checks = 0
        chk = getattr(self, "chk_gpu_b", None)
        if chk is not None and chk.isChecked() != on:
            chk.blockSignals(True)
            chk.setChecked(on)
            chk.blockSignals(False)
        self._gpu_apply_mode()
        self._request_cap_repaint()
        if save:
            try:
                self._save_settings(quiet=True)
            except Exception:
                pass

    def _gpu_widget_ready(self, gl):
        self._gpu_attempt_t = 0.0
        try:
            log_error("gpu-monitor-b",
                      text=f"superfície {gl.kind} pronta (OpenGL 3.3)")
        except Exception:
            pass

    def _gpu_fallback(self, reason):
        """GPU falhou: volta ao motor CPU na hora, sem tela preta."""
        if getattr(self, "_gpu_failed", False):
            return
        self._gpu_failed = True
        self._gpu_fail_reason = str(reason or "falha desconhecida")
        try:
            log_error("gpu-monitor-b-fallback",
                      text=self._gpu_fail_reason)
        except Exception:
            pass
        self._gpu_apply_mode()
        # motores CPU acordam já; próximos frames vão p/ eles
        try:
            self._mosaic_engine_ensure()
            self._cap_engine_ensure()
            self._cap_composite_t = 0.0
        except Exception:
            pass
        self._request_cap_repaint()
        try:
            self._set_pvw_status(
                "Motor GPU indisponível nesta máquina — Monitor B "
                f"no motor CPU (reserva automática). {reason}")
        except Exception:
            pass

    def _gpu_submit(self, name, frame, gen=0):
        """Frame novo p/ o hub GPU (thread do backend: só mailbox)."""
        try:
            hub = getattr(self, "_gpu_hub", None)
            if hub is None:
                return False
            hub.submit(name, frame, gen)
            if self._gpu_seen_gen.get(name) != gen:
                self._gpu_seen_gen[name] = gen
                try:
                    sw, sh, _r = _mosaic_display_size(frame)
                except Exception:
                    sw = sh = 0
                self._gpu_first_signal.emit(name, int(gen or 0),
                                            int(sw), int(sh))
            now = time.time()
            if now - float(self._gpu_last_signal_t or 0.0) >= 0.008:
                self._gpu_last_signal_t = now
                self._gpu_frame_signal.emit()
            return True
        except Exception:
            return False

    def _gpu_warm_cpu(self, name, frame, cpu_submit):
        """1 frame a cada ~2 s p/ o motor CPU: reserva quente p/
        fallback instantâneo, sem pagar a conversão por frame."""
        try:
            now = time.time()
            if now - float(self._gpu_warm_t.get(name) or 0.0) >= 2.0:
                self._gpu_warm_t[name] = now
                cpu_submit(frame)
        except Exception:
            pass

    def _gpu_on_frame_signal(self):
        self._request_cap_repaint()

    def _gpu_on_first_frame(self, name, gen, sw, sh):
        """Efeitos do 1º frame que antes vinham do motor CPU."""
        try:
            stage = self.capture
            if name.startswith("mosaic"):
                i = int(name[-1])
                if stage.mosaic_frames[i] is None:
                    tile = QImage(2, 2, QImage.Format_RGB32)
                    tile.fill(QColor(8, 10, 16))
                    stage.mosaic_frames[i] = tile
                if stage.mosaic_errors[i]:
                    stage.mosaic_errors[i] = ""
                    self._mosaic_refresh_ui()
                _dt, heavy = _mosaic_frame_limits(sw, sh)
                if heavy and not self._mosaic_heavy_warned[i] \
                        and stage.mosaic_paths[i]:
                    self._mosaic_heavy_warned[i] = True
                    stage.mosaic_heavy[i] = True
                    self._set_pvw_status(
                        f"Mosaico vídeo {i + 1} é pesado ({sw}x{sh}) — "
                        "motor GPU apresenta sem degradar a resolução")
            elif name == "cap0":
                stage.camera_on = True
                stage.show_camera = True
                self._last_cam_frame_t = time.time()
                self._last_cam_image_t = time.time()
            elif name == "cap1":
                stage.show_image = True
                if getattr(self, "_bg_loading", False):
                    self._bg_loading = False
                    if not getattr(stage, "bg_playing", False):
                        try:
                            if self._cap_player is not None:
                                self._cap_player.pause()
                        except Exception:
                            pass
                        self._set_pvw_status(
                            "Vídeo pronto · "
                            f"{Path(str(stage.bg_path or '')).name} "
                            "(pause) · clique=play · scroll=tamanho")
            elif name == "cap2":
                stage.show_image2 = True
                if getattr(self, "_vid2_loading", False):
                    self._vid2_loading = False
                    want_play = bool(getattr(self, "_vid2_want_play",
                                             False))
                    self._vid2_want_play = False
                    pl = getattr(self, "_cap_player2", None)
                    try:
                        if want_play:
                            if pl is not None:
                                pl.play()
                            stage.vid2_playing = True
                        else:
                            if pl is not None:
                                pl.pause()
                            stage.vid2_playing = False
                    except Exception:
                        pass
                    self._vidq_refresh_label()
            self._request_cap_repaint()
        except Exception:
            pass

    # -- cena em camadas (mesma composição do desenho CPU) -------------
    def _gpu_image_layer(self, obj, rect, fit="fit", src_rect=None,
                         shape=None, alpha=1.0):
        if obj is None:
            return None
        try:
            if obj.isNull():
                return None
            key = ("img", id(obj), int(obj.cacheKey()),
                   int(obj.width()), int(obj.height()))
        except Exception:
            return None
        return {"kind": "image", "image": obj, "key": key,
                "rect": rect, "fit": fit, "src_rect": src_rect,
                "shape": shape, "alpha": alpha}

    def _gpu_video_layer(self, name, rect, fit="crop", src_rect=None,
                         shape=None):
        cur = self._gpu_hub.get(name) if getattr(
            self, "_gpu_hub", None) else None
        if not cur or cur.get("frame") is None:
            return None
        return {"kind": "video",
                "source": {"name": name, "frame": cur["frame"],
                           "seq": cur["seq"]},
                "rect": rect, "fit": fit, "src_rect": src_rect,
                "shape": shape, "alpha": 1.0}

    def _gpu_text_layer(self, key, rect, draw_fn):
        """Texto de aviso cacheado como imagem transparente."""
        cache = getattr(self, "_gpu_text_cache", None)
        if cache is None:
            cache = self._gpu_text_cache = {}
        img = cache.get(key)
        if img is None:
            img = QImage(max(2, int(rect[2])), max(2, int(rect[3])),
                         QImage.Format_RGBA8888_Premultiplied)
            img.fill(Qt.transparent)
            p = QPainter(img)
            try:
                draw_fn(p, img.width(), img.height())
            finally:
                p.end()
            if len(cache) > 16:
                cache.clear()
            cache[key] = img
        return self._gpu_image_layer(img, rect, fit="fit")

    def _gpu_shaped_layer(self, name, fallback_img, shape, scale, pos):
        """Câmera/vídeo-sobre com formato (full/círculo/quad/vert)."""
        shape = str(shape or "full").lower()
        cur = self._gpu_hub.get(name) if getattr(
            self, "_gpu_hub", None) else None
        if cur and cur.get("frame") is not None:
            iw, ih, _r = _mosaic_display_size(cur["frame"])
        elif fallback_img is not None and not fallback_img.isNull():
            iw, ih = fallback_img.width(), fallback_img.height()
        else:
            return None
        if iw < 1 or ih < 1:
            return None
        if shape == "vertical":
            src_r = source_rect_for_aspect(iw, ih, 9, 16)
        elif shape in ("square", "circle"):
            src_r = source_rect_for_aspect(iw, ih, 1, 1)
        else:
            src_r = QRect(0, 0, iw, ih)
        rect_q = camera_dest_rect(src_r.width(), src_r.height(),
                                  shape, scale, pos,
                                  CANVAS_W, CANVAS_H)
        rect = (rect_q.x(), rect_q.y(),
                rect_q.width(), rect_q.height())
        src = (src_r.x(), src_r.y(), src_r.width(), src_r.height())
        layer = self._gpu_video_layer(name, rect, fit="fit",
                                      src_rect=src, shape=shape)
        if layer is not None:
            return layer
        return self._gpu_image_layer(fallback_img, rect, fit="fit",
                                     src_rect=src, shape=shape)

    def _gpu_scene_layers(self):
        """Camadas da cena do Monitor B em coordenadas 1920x1080.

        Espelha paint_capture_scene: mosaico OU fundo+vídeo-sobre+
        câmera, sempre com overlays por cima."""
        stage = self.capture
        layers = []
        if getattr(stage, "mosaic_on", False):
            layers.extend(self._gpu_mosaic_layers())
        else:
            layers.append({"kind": "color",
                           "rect": (0, 0, CANVAS_W, CANVAS_H),
                           "color": QColor(stage.bg_color),
                           "alpha": 1.0})
            layers.extend(self._gpu_capture_layers())
        ov = self._cap_overlay_layer(CANVAS_W, CANVAS_H)
        if ov is not None:
            layer = self._gpu_image_layer(
                ov, (0, 0, CANVAS_W, CANVAS_H), fit="fit")
            if layer is not None:
                layers.append(layer)
        return [l for l in layers if l is not None]

    def _gpu_mosaic_layers(self):
        stage = self.capture
        layers = []
        order = list(getattr(stage, "mosaic_order", [0, 1, 2])
                     or [0, 1, 2])
        visible = list(getattr(stage, "mosaic_visible",
                               [True, True, True])
                       or [True, True, True])
        shown = [sp for sp in order
                 if 0 <= sp < 3 and visible[sp]] or [0]
        n = len(shown)
        rects = {}
        for pos, sp in enumerate(shown):
            x = int(round(pos * CANVAS_W / n))
            w = int(round((pos + 1) * CANVAS_W / n)) - x
            rects[sp] = (x, 0, w, CANVAS_H)
        fit = str(getattr(stage, "mosaic_fit", "crop") or "crop")
        for sp in shown:
            rect = rects[sp]
            if sp == 2:
                tile = getattr(stage, "mosaic_panel_tile", None)
                layer = self._gpu_image_layer(tile, rect, fit="fit")
                if layer is None:
                    layer = {"kind": "color", "rect": rect,
                             "color": QColor(getattr(
                                 stage, "mosaic_panel_bg",
                                 QColor(16, 24, 48))),
                             "alpha": 1.0}
                layers.append(layer)
                continue
            i = sp
            dest = rect
            cur = self._gpu_hub.get(f"mosaic{i}")
            if fit == "fit" and cur and cur.get("frame") is not None:
                dw, dh, _r = _mosaic_display_size(cur["frame"])
                if dw > 0 and dh > 0:
                    scale = min(rect[2] / float(dw),
                                rect[3] / float(dh))
                    iw = max(2, int(dw * scale))
                    ih = max(2, int(dh * scale))
                    dest = (rect[0] + (rect[2] - iw) // 2,
                            (rect[3] - ih) // 2, iw, ih)
                    layers.append({"kind": "color", "rect": rect,
                                   "color": QColor(8, 10, 16),
                                   "alpha": 1.0})
            layer = self._gpu_video_layer(f"mosaic{i}", dest,
                                          fit=fit)
            if layer is None:
                tile = (stage.mosaic_frames[i]
                        if i < len(stage.mosaic_frames) else None)
                layer = self._gpu_image_layer(tile, rect, fit="fit")
            if layer is not None:
                layers.append(layer)
                continue
            layers.append({"kind": "color", "rect": rect,
                           "color": QColor(8, 10, 16), "alpha": 1.0})
            err = str(stage.mosaic_errors[i] or "") \
                if i < len(stage.mosaic_errors) else ""
            path = stage.mosaic_paths[i] \
                if i < len(stage.mosaic_paths) else None
            if err:
                msg = f"Vídeo {i + 1}\n{err}"
            elif path:
                msg = f"Vídeo {i + 1}\ncarregando…"
            else:
                msg = (f"Vídeo {i + 1}\nescolha um vídeo\n"
                       "nos controles do mosaico")

            def _draw_warn(p, w, h, msg=msg):
                p.setPen(QColor(150, 190, 230))
                p.setFont(QFont("Segoe UI", max(18, int(h * 0.032)),
                                QFont.Bold))
                p.drawText(QRect(16, 0, max(2, w - 32), h),
                           Qt.AlignCenter | Qt.TextWordWrap, msg)
            layers.append(self._gpu_text_layer(
                ("mosaic-warn", i, msg, rect[2]), rect, _draw_warn))
        return layers

    def _gpu_capture_layers(self):
        stage = self.capture
        layers = []
        cam_want = bool(getattr(stage, "show_camera", True)
                        and getattr(stage, "camera_on", False))
        cur_cam = self._gpu_hub.get("cap0")
        cam_on = cam_want and (
            (cur_cam and cur_cam.get("frame") is not None)
            or (stage.camera_frame is not None
                and not stage.camera_frame.isNull()))
        kind = str(getattr(stage, "bg_kind", "") or "")
        cur_bg = self._gpu_hub.get("cap1")
        has_vid = (cur_bg and cur_bg.get("frame") is not None) or (
            getattr(stage, "video_frame", None) is not None
            and not stage.video_frame.isNull())
        has_img = (stage.show_image and stage.image is not None
                   and not stage.image.isNull()) or has_vid
        # 1) fundo / slideshow / vídeo / gif / imagem
        if has_img:
            slide = getattr(stage, "slide_frame", None)
            if kind == "slideshow" and slide is not None \
                    and not slide.isNull():
                layers.append(self._gpu_image_layer(
                    slide, (0, 0, CANVAS_W, CANVAS_H), fit="fit"))
            elif has_vid and kind == "video":
                if cur_bg and cur_bg.get("frame") is not None:
                    pw, ph, _r = _mosaic_display_size(
                        cur_bg["frame"])
                else:
                    pw = max(1, stage.video_frame.width())
                    ph = max(1, stage.video_frame.height())
                ar = pw / float(max(1, ph))
                sc = max(0.08, min(2.0, float(
                    getattr(stage, "bg_scale", 1.0) or 1.0)))
                if CANVAS_W / float(CANVAS_H) > ar:
                    dh = max(16, int(CANVAS_H * sc))
                    dw = max(16, int(dh * ar))
                else:
                    dw = max(16, int(CANVAS_W * sc))
                    dh = max(16, int(dw / ar))
                nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
                x = int(float(nx) * CANVAS_W - dw / 2)
                y = int(float(ny) * CANVAS_H - dh / 2)
                rect = clamp_rect_inside(x, y, dw, dh,
                                         CANVAS_W, CANVAS_H)
                layer = self._gpu_video_layer("cap1", rect,
                                              fit="fit")
                if layer is None:
                    layer = self._gpu_image_layer(
                        stage.video_frame, rect, fit="fit")
                layers.append(layer)
            elif stage.image is not None \
                    and not stage.image.isNull():
                pix = stage.image
                pw, ph = max(1, pix.width()), max(1, pix.height())
                ar = pw / float(ph)
                if cam_on:
                    # cover com bg_scale/bg_pos (igual _draw_cover)
                    if CANVAS_W / float(CANVAS_H) < ar:
                        dh0, dw0 = CANVAS_H, int(CANVAS_H * ar)
                    else:
                        dw0, dh0 = CANVAS_W, int(CANVAS_W / ar)
                    sc = max(0.30, min(1.5, float(
                        getattr(stage, "bg_scale", 1.0) or 1.0)))
                else:
                    if CANVAS_W / float(CANVAS_H) > ar:
                        dh0 = CANVAS_H
                        dw0 = int(dh0 * ar)
                    else:
                        dw0 = CANVAS_W
                        dh0 = int(dw0 / ar)
                    sc = max(0.30, min(3.0, float(
                        getattr(stage, "bg_scale", 1.0) or 1.0)))
                dw = max(8, int(dw0 * sc))
                dh = max(8, int(dh0 * sc))
                nx, ny = getattr(stage, "bg_pos", (0.5, 0.5))
                x = int(float(nx) * CANVAS_W - dw / 2)
                y = int(float(ny) * CANVAS_H - dh / 2)
                if dw >= CANVAS_W:
                    x = (CANVAS_W - dw) // 2
                else:
                    x = max(0, min(CANVAS_W - dw, x))
                if dh >= CANVAS_H:
                    y = (CANVAS_H - dh) // 2
                else:
                    y = max(0, min(CANVAS_H - dh, y))
                layers.append(self._gpu_image_layer(
                    pix, (x, y, dw, dh), fit="fit"))
        # 1b) vídeo/imagem sobre
        if getattr(stage, "show_image2", True):
            layers.append(self._gpu_shaped_layer(
                "cap2", getattr(stage, "image2", None)
                if not (getattr(stage, "video_frame2", None)
                        is not None
                        and not stage.video_frame2.isNull())
                else stage.video_frame2,
                getattr(stage, "vid2_shape", "full"),
                getattr(stage, "vid2_scale", 0.4),
                getattr(stage, "vid2_pos", (0.8, 0.75))))
        # 2) câmera
        if cam_want and not cam_on:
            rect = (CANVAS_W // 4, CANVAS_H // 4,
                    CANVAS_W // 2, CANVAS_H // 2)
            layers.append({"kind": "color", "rect": rect,
                           "color": QColor(20, 40, 60), "alpha": 1.0})

            def _draw_cam_wait(p, w, h):
                p.setPen(QColor(150, 200, 255))
                p.setFont(QFont("Segoe UI", 34, QFont.Bold))
                p.drawText(QRect(0, h // 2 - 30, w, 60),
                           Qt.AlignCenter, "Câmera…")
            layers.append(self._gpu_text_layer(
                ("cam-wait",), rect, _draw_cam_wait))
        if cam_on:
            layers.append(self._gpu_shaped_layer(
                "cap0", stage.camera_frame,
                getattr(stage, "cam_shape", "full"),
                getattr(stage, "media_scale", 1.0),
                getattr(stage, "media_pos", (0.5, 0.5))))
        return layers

    def _gpu_watchdog(self):
        """1x/s: contexto que não nasce, apresentação parada ou
        preto com fonte clara -> reserva CPU automática."""
        if not self._gpu_is_active():
            return
        try:
            if self.isMinimized() or not self.isVisible():
                return
            widgets = []
            for owner, kind in self._gpu_owners():
                gl = getattr(owner, "_gpu_widget", None)
                if gl is not None and gl.isVisible() \
                        and owner.isVisible():
                    widgets.append(gl)
            if not widgets:
                return
            ready = [g for g in widgets if g.ready]
            if not ready:
                if self._gpu_attempt_t and \
                        time.time() - self._gpu_attempt_t > 4.0:
                    self._gpu_fallback(
                        "contexto OpenGL não iniciou")
                return
            self._gpu_attempt_t = 0.0
            # apresentação parada com frames chegando
            arrivals = sum(self._gpu_hub.arrival_fps(n) for n in
                           ("mosaic0", "mosaic1", "cap0", "cap1",
                            "cap2"))
            presents = sum(g.present_count for g in ready)
            if arrivals > 5.0 and presents == self._gpu_last_present:
                self._gpu_stall_checks += 1
                if self._gpu_stall_checks >= 3:
                    self._gpu_fallback(
                        "apresentação GPU parada com vídeo chegando")
                    return
            else:
                self._gpu_stall_checks = 0
            self._gpu_last_present = presents
            # luminância: fonte clara + PVW preto repetido = quebrado
            expected = self._gpu_hub.expected_luminance(
                ("mosaic0", "mosaic1", "cap0", "cap1", "cap2"))
            pv = getattr(self, "preview_capture", None)
            gl = getattr(pv, "_gpu_widget", None) if pv else None
            self._gpu_lum_tick = int(getattr(
                self, "_gpu_lum_tick", 0) or 0) + 1
            if expected is not None and expected > 40.0 \
                    and self._gpu_lum_tick % 2 == 0 \
                    and gl is not None and gl.ready \
                    and gl.isVisible() \
                    and not getattr(self, "_cap_blackout", False):
                img = gl.grabFramebuffer()
                if img is not None and not img.isNull() \
                        and img.width() > 8 and img.height() > 8:
                    total = 0.0
                    count = 0
                    for gy in range(1, 8):
                        for gx in range(1, 8):
                            c = img.pixelColor(
                                img.width() * gx // 8,
                                img.height() * gy // 8)
                            total += (c.red() + c.green()
                                      + c.blue()) / 3.0
                            count += 1
                    mean = total / max(1, count)
                    if mean < 3.0:
                        self._gpu_black_checks += 1
                        if self._gpu_black_checks >= 3:
                            self._gpu_fallback(
                                "tela preta com vídeo claro "
                                f"(fonte ~{expected:.0f}, "
                                f"tela ~{mean:.0f})")
                    else:
                        self._gpu_black_checks = 0
        except Exception:
            pass

    def _perf_diag_tick(self):
        """Diagnóstico + MODO PRODUÇÃO ADAPTATIVO (1x/s, v1.7.4).

        Mede p95 do intervalo de apresentação e custo do composto
        na GUI. Sobrecarga sustentada (2 s): canvas interno cai
        100% -> 75% -> 50% (fluidez primeiro). Folga sustentada
        (10 s): volta um nível. Sem mídia ao vivo, não mexe."""
        lbl = getattr(self, "lbl_perf_b", None)
        if lbl is None:
            return
        try:
            now = time.time()

            def _fps(times):
                recent = [t for t in (times or []) if now - t <= 2.0]
                return len(recent) / 2.0

            def _p95(vals):
                v = sorted(vals or [])
                return v[min(len(v) - 1, int(0.95 * len(v)))] if v else 0.0

            # v1.8.0: watchdog GPU + diagnóstico do motor
            self._gpu_watchdog()
            gpu_on = self._gpu_is_active()
            parts = []
            if gpu_on:
                gls = []
                for owner, _kind in self._gpu_owners():
                    gl = getattr(owner, "_gpu_widget", None)
                    if gl is not None and gl.ready:
                        gls.append(gl)
                if gls:
                    fps_g, p95_g = max(
                        (g.present_stats() for g in gls),
                        key=lambda t: t[0])
                    parts.append(
                        f"motor GPU {fps_g:.0f} fps"
                        f" · p95 {p95_g:.0f} ms")
                else:
                    parts.append("motor GPU iniciando…")
                names_g = {"mosaic0": "vídeo 1", "mosaic1": "vídeo 2",
                           "cap0": "câmera", "cap1": "fundo",
                           "cap2": "vídeo sobre"}
                for nm, rotulo in names_g.items():
                    f_in = self._gpu_hub.arrival_fps(nm)
                    if f_in > 0.5:
                        parts.append(f"{rotulo} {f_in:.0f} fps")
            elif getattr(self, "_gpu_failed", False):
                parts.append("motor CPU (reserva — GPU falhou)")
            else:
                parts.append("motor CPU")
            p95s = []
            ratios = []   # p95 / ritmo esperado (fonte 20 fps regular não é sobrecarga)
            eng = getattr(self, "_mosaic_engine", None)
            if not gpu_on and getattr(self.capture, "mosaic_on",
                                      False) and eng:
                p95 = _p95(eng.stats_present_ms[-90:])
                if p95:
                    p95s.append(p95)
                    ratios.append(p95 / max(1.0, eng._pace_dt() * 1000))
                parts.append(
                    f"mosaico {_fps(eng.stats_out_t):.0f} fps"
                    f" · p95 {p95:.0f} ms"
                    f" · desc. {sum(eng.stats_frames_dropped)}")
            cap = getattr(self, "_cap_engine", None)
            if not gpu_on and cap is not None:
                names = {0: "câmera", 1: "fundo", 2: "vídeo sobre"}
                for slot in (0, 1, 2):
                    f = _fps(cap.stats_out_t.get(slot, []))
                    if f > 0.5:
                        parts.append(
                            f"{names[slot]} {f:.0f} fps"
                            f" · desc. {cap.stats_frames_dropped[slot]}")
                # captura emite por slot; p95 dela não entra no
                # adaptativo (quem manda é mosaico + custo GUI)
            level = int(getattr(self, "_prod_level", 0) or 0)
            gui_p95 = _p95(getattr(self, "_gui_composite_ms", [])[-90:])
            # --- controlador adaptativo ---
            # só em produção real (telão aberto): sem telão a
            # qualidade fica total e nada oscila durante ajustes
            # GPU: sem queda adaptativa de resolução (v1.8.0)
            if gpu_on and int(getattr(self, "_prod_level", 0) or 0):
                self._apply_prod_level(0)
            live = (not gpu_on and bool(parts)
                    and bool(getattr(self, "capture_outputs", None))
                    and (eng is None or _fps(eng.stats_out_t) >= 10))
            if live and (p95s or gui_p95):
                worst = max(ratios) if ratios else 1.0
                over = worst > 1.6 or gui_p95 > 18
                under = worst < 1.18 and gui_p95 < 7
                self._prod_over = (int(getattr(self, "_prod_over", 0) or 0)
                                   + 1) if over else 0
                self._prod_under = (int(getattr(self, "_prod_under", 0)
                                        or 0) + 1) if under else 0
                if self._prod_over >= 8 and level < 2:
                    level += 1
                    self._prod_over = 0
                    self._apply_prod_level(level)
                elif self._prod_under >= 10 and level > 0:
                    level -= 1
                    self._prod_under = 0
                    self._apply_prod_level(level)
            if level:
                parts.append(f"produção {int((1.0, 0.75, 0.5)[level] * 100)}%")
            lbl.setText("Monitor B: " + (" · ".join(parts)
                                         if parts else "—"))
        except Exception:
            pass

    def _apply_prod_level(self, level):
        """Aplica a escala do modo produção aos dois motores."""
        level = max(0, min(2, int(level)))
        self._prod_level = level
        scale = (1.0, 0.75, 0.5)[level]
        try:
            eng = getattr(self, "_mosaic_engine", None)
            if eng is not None:
                w, h = eng.set_scale(scale)
                self.capture.mosaic_space_w = list(
                    eng.layout()[2])
                self._cap_composite_t = 0.0
        except Exception:
            pass
        try:
            cap = getattr(self, "_cap_engine", None)
            if cap is not None:
                cap.set_scale(scale)
        except Exception:
            pass
        try:
            self._set_pvw_status(
                "Modo produção Monitor B: "
                + ("qualidade total" if level == 0 else
                   f"fluidez priorizada ({int(scale * 100)}% interno)"))
        except Exception:
            pass

    def _mosaic_engine_ensure(self):
        """Cria (uma vez) o motor + thread própria do mosaico."""
        if getattr(self, "_mosaic_engine", None) is not None:
            return self._mosaic_engine
        engine = _MosaicEngine()
        thread = QThread(self)
        engine.moveToThread(thread)
        engine.frame_ready.connect(self._mosaic_engine_frame)
        thread.started.connect(engine.start)
        self._mosaic_engine = engine
        self._mosaic_thread = thread
        try:  # modo produção já decidido vale p/ motor novo
            _lvl = int(getattr(self, "_prod_level", 0) or 0)
            if _lvl:
                engine.set_scale((1.0, 0.75, 0.5)[_lvl])
        except Exception:
            pass
        engine.set_fit(getattr(self.capture, "mosaic_fit", "crop"))
        engine.set_enabled(bool(getattr(self.capture, "mosaic_on", False)))
        for i in range(MOSAIC_LANES):
            self._mosaic_lane_gen[i] = engine.set_lane(
                i, bool(self.capture.mosaic_paths[i]))
            tile = self.capture.mosaic_frames[i]
            if tile is not None and not tile.isNull():
                engine.set_tile_image(i, tile)
        # v1.6.1: tile cacheado do 3º espaço (renderiza 1x se faltar)
        if getattr(self.capture, "mosaic_panel_tile", None) is None:
            self._mosaic_panel_render_base()
            self._mosaic_panel_render_text()
        if self.capture.mosaic_panel_tile is not None:
            engine.set_static_tile(self.capture.mosaic_panel_tile)
        # v1.7.0: ordem/visibilidade salvas valem desde o início
        try:
            widths = engine.set_layout(self.capture.mosaic_order,
                                       self.capture.mosaic_visible)
            self.capture.mosaic_space_w = list(widths)
        except Exception:
            pass
        thread.start(QThread.Priority.HighPriority)
        return engine

    def _mosaic_engine_set_lane(self, i, has_video):
        try:
            if getattr(self, "_gpu_hub", None) is not None:
                self._gpu_hub.clear(f"mosaic{i}")
            self._gpu_seen_gen.pop(f"mosaic{i}", None)
        except Exception:
            pass
        eng = self._mosaic_engine_ensure()
        self._mosaic_lane_gen[i] = eng.set_lane(i, has_video)
        return eng

    def _mosaic_engine_stop(self):
        """Para a thread do motor (fechamento do programa)."""
        try:
            if getattr(self, "_mosaic_engine", None) is not None:
                from PySide6.QtCore import QMetaObject
                QMetaObject.invokeMethod(
                    self._mosaic_engine, "stop",
                    Qt.ConnectionType.QueuedConnection)
            if getattr(self, "_mosaic_thread", None) is not None:
                self._mosaic_thread.quit()
                self._mosaic_thread.wait(1500)
        except Exception:
            pass
        self._mosaic_engine = None
        self._mosaic_thread = None

    def _mosaic_fit_changed(self, *_):
        fit = self.combo_mosaic_fit.currentData() or "crop"
        self.capture.mosaic_fit = fit
        if getattr(self, "_mosaic_engine", None) is not None:
            # tiles precisam ser refeitos no novo encaixe: limpa e
            # pede frame novo aos players (sink volta a entregar)
            self._mosaic_engine.set_fit(fit)
            for i in range(MOSAIC_LANES):
                self.capture.mosaic_frames[i] = None
                self._mosaic_engine.set_tile_image(i, None)
                self._mosaic_engine_set_lane(
                    i, bool(self.capture.mosaic_paths[i]))
                try:
                    if self._mosaic_sinks[i] is not None:
                        self._mosaic_sinks[i].setActive(True)
                except Exception:
                    pass
        self._mosaic_refresh_ui()

    def _mosaic_submit_frame(self, i, frame, seq=None):
        """Callback do sink (thread do backend): só entrega ao motor.

        Nenhuma conversão/desenho aqui — custo de microssegundos.
        Mosaico desligado e já com tile: descarta (custo zero).
        """
        try:
            if seq is not None and seq != self._mosaic_load_seq[i]:
                return  # frame do vídeo anterior, já trocado/removido
            stage = self.capture
            if not stage.mosaic_on and stage.mosaic_frames[i] is not None:
                return
            engine = getattr(self, "_mosaic_engine", None)
            # v1.8.0: mosaico ligado + GPU ativa = frame direto p/
            # textura (sem conversão CPU); CPU recebe 1 frame/2 s
            # só p/ manter a reserva quente p/ fallback.
            if stage.mosaic_on and self._gpu_is_active():
                if self._gpu_submit(f"mosaic{i}", frame,
                                    gen=int(seq or 0)):
                    if engine is not None:
                        self._gpu_warm_cpu(
                            f"mosaic{i}", frame,
                            lambda fr, i=i: engine.submit_frame(i, fr))
                    return
            if engine is None:
                return
            engine.submit_frame(i, frame)
        except Exception:
            pass

    # compat: nome antigo do callback
    _mosaic_on_frame = _mosaic_submit_frame

    def _mosaic_engine_frame(self, canvas, tiles, gens=None):
        """Canvas pronto do motor (thread da GUI): guarda e redesenha."""
        try:
            stage = self.capture
            stage.mosaic_canvas = canvas
            for i in range(MOSAIC_LANES):
                if not stage.mosaic_paths[i]:
                    stage.mosaic_frames[i] = None
                elif (gens is not None and i < len(gens)
                        and gens[i] != self._mosaic_lane_gen[i]):
                    pass  # canvas de antes da troca: tile velho, ignora
                elif i < len(tiles) and tiles[i] is not None:
                    stage.mosaic_frames[i] = tiles[i]
                # aviso discreto de vídeo pesado (1x por inserção)
                eng = getattr(self, "_mosaic_engine", None)
                if (eng is not None and eng.heavy[i]
                        and not self._mosaic_heavy_warned[i]
                        and stage.mosaic_paths[i]):
                    self._mosaic_heavy_warned[i] = True
                    stage.mosaic_heavy[i] = True
                    sw, sh = eng.source_size[i]
                    self._set_pvw_status(
                        f"Mosaico vídeo {i + 1} é pesado ({sw}x{sh}) — "
                        "o motor limita o ritmo da faixa para não travar")
                if stage.mosaic_errors[i] and stage.mosaic_frames[i] is not None:
                    stage.mosaic_errors[i] = ""
                    self._mosaic_refresh_ui()
            if not stage.mosaic_on:
                # 1º frame guardado; pausa até o mosaico ser ligado
                for i in range(MOSAIC_LANES):
                    try:
                        if self._mosaic_sinks[i] is not None:
                            self._mosaic_sinks[i].setActive(False)
                        if self._mosaic_players[i] is not None:
                            self._mosaic_players[i].pause()
                    except Exception:
                        pass
                self._cap_composite_t = 0.0
                return
            self._mosaic_request_repaint()
        except Exception:
            pass

    def _draw_mosaic_scene(self, painter, w, h):
        """Desenha o mosaico na cena w x h (canvas do motor + avisos)."""
        stage = self.capture
        canvas = getattr(stage, "mosaic_canvas", None)
        if canvas is not None and not canvas.isNull():
            painter.drawImage(QRect(0, 0, w, h), canvas)
        else:
            # sem canvas ainda (motor aquecendo): faixas escuras
            painter.fillRect(0, 0, w, h, QColor(8, 10, 16))
        # avisos de faixa vazia/erro por cima (texto estático, barato)
        frames = list(getattr(stage, "mosaic_frames", [None] * 2) or [None] * 2)
        paths = list(getattr(stage, "mosaic_paths", [None] * 2) or [None] * 2)
        errors = list(getattr(stage, "mosaic_errors", [""] * 2) or [""] * 2)
        # v1.7.0: posição/largura de cada vertical conforme a
        # ordem e quais estão ligadas (426/639/1278 no canvas)
        order = list(getattr(stage, "mosaic_order", [0, 1, 2]) or [0, 1, 2])
        visible = list(getattr(stage, "mosaic_visible",
                               [True, True, True]) or [True, True, True])
        widths = list(getattr(stage, "mosaic_space_w",
                              [MOSAIC_LANE_W] * 3) or [MOSAIC_LANE_W] * 3)
        rects = {}
        _x = 0.0
        shown = [sp for sp in order if visible[sp]]
        for pos, sp in enumerate(shown):
            _cw = (canvas.width() if canvas is not None
                   and not canvas.isNull() else MOSAIC_CANVAS_W)
            _wdt = w - _x if pos == len(shown) - 1 else \
                widths[sp] / float(_cw) * w
            rects[sp] = QRect(int(round(_x)), 0,
                              max(1, int(round(_wdt))), h)
            _x += _wdt
        # espaço de foto sem canvas ainda: tile cacheado direto
        if (canvas is None or canvas.isNull()) and 2 in rects:
            _pt = getattr(stage, "mosaic_panel_tile", None)
            if _pt is not None and not _pt.isNull():
                painter.drawImage(rects[2], _pt)
        for i in range(MOSAIC_LANES):
            if i not in rects:
                continue  # vertical desligada: sem aviso
            img = frames[i] if i < len(frames) else None
            if img is not None and not img.isNull():
                continue
            dest = rects[i]
            err = str(errors[i] or "") if i < len(errors) else ""
            if err:
                msg = f"Vídeo {i + 1}\n{err}"
            elif i < len(paths) and paths[i]:
                msg = f"Vídeo {i + 1}\ncarregando…"
            else:
                msg = f"Vídeo {i + 1}\nescolha um vídeo\nnos controles do mosaico"
            painter.setPen(QColor(150, 190, 230))
            f = QFont("Segoe UI", max(18, int(h * 0.032)), QFont.Bold)
            painter.setFont(f)
            painter.drawText(dest.adjusted(16, 0, -16, 0),
                             Qt.AlignCenter | Qt.TextWordWrap, msg)

    # ===== v1.6.1: 3º espaço do mosaico (foto/fundo + texto) =====
    # Tile estático CACHEADO: base (fundo+foto) renderizada 1x por
    # mudança de foto/fundo/encaixe; texto desenhado sobre CÓPIA da
    # base 1x por mudança de texto/cor/fonte/alinhamento. O tile
    # pronto vai ao motor (set_static_tile) e é só copiado no canvas
    # quando ele compõe — zero redesenho por frame, sem travar.

    def _mosaic_panel_width(self):
        """Largura atual da vertical de foto (426/639/1278)."""
        try:
            return max(64, int(self.capture.mosaic_space_w[2]))
        except Exception:
            return MOSAIC_LANE_W

    def _mosaic_panel_render_base(self):
        """Renderiza fundo+foto do espaço de foto (cache; 1x/mudança,
        na largura atual da vertical)."""
        stage = self.capture
        lane_w = self._mosaic_panel_width()
        tile = QImage(lane_w, MOSAIC_CANVAS_H, QImage.Format_RGB32)
        bg = QColor(getattr(stage, "mosaic_panel_bg", QColor(16, 24, 48)))
        tile.fill(bg if bg.isValid() else QColor(16, 24, 48))
        img = getattr(stage, "mosaic_panel_image", None)
        if img is not None and not img.isNull():
            pw, ph = max(1, img.width()), max(1, img.height())
            p = QPainter(tile)
            try:
                # foto é estática: suavização aqui é 1x, não por frame
                p.setRenderHint(QPainter.SmoothPixmapTransform, True)
                if getattr(stage, "mosaic_panel_fit", "crop") == "fit":
                    scale = min(lane_w / float(pw),
                                MOSAIC_CANVAS_H / float(ph))
                    dw = max(1, int(pw * scale))
                    dh = max(1, int(ph * scale))
                    p.drawImage(QRect((lane_w - dw) // 2,
                                      (MOSAIC_CANVAS_H - dh) // 2, dw, dh),
                                img)
                else:  # crop central, sem distorcer
                    strip_ar = lane_w / float(MOSAIC_CANVAS_H)
                    src_ar = pw / float(ph)
                    if src_ar > strip_ar:
                        sw = max(1, int(ph * strip_ar))
                        src = QRect((pw - sw) // 2, 0, sw, ph)
                    else:
                        sh = max(1, int(pw / strip_ar))
                        src = QRect(0, (ph - sh) // 2, pw, sh)
                    p.drawImage(QRect(0, 0, lane_w, MOSAIC_CANVAS_H),
                                img, src)
            finally:
                p.end()
        stage.mosaic_panel_base = tile
        stage.mosaic_panel_base_renders = int(
            getattr(stage, "mosaic_panel_base_renders", 0) or 0) + 1
        return tile

    def _mosaic_panel_render_text(self):
        """Tile final = cópia da base cacheada + texto (1x por mudança)."""
        stage = self.capture
        lane_w = self._mosaic_panel_width()
        base = getattr(stage, "mosaic_panel_base", None)
        if base is None or base.isNull():
            base = self._mosaic_panel_render_base()
        tile = base.copy()
        text = str(getattr(stage, "mosaic_panel_text", "") or "")
        if text.strip():
            p = QPainter(tile)
            try:
                p.setRenderHint(QPainter.Antialiasing, True)
                p.setRenderHint(QPainter.TextAntialiasing, True)
                size = max(16, min(260, int(
                    (getattr(stage, "mosaic_panel_font", 54) or 54)
                    * min(1.7, lane_w / float(MOSAIC_LANE_W)))))
                font = QFont("Segoe UI", size, QFont.Bold)
                font.setPixelSize(size)
                p.setFont(font)
                align = {"top": Qt.AlignTop, "bottom": Qt.AlignBottom}.get(
                    getattr(stage, "mosaic_panel_align", "middle"),
                    Qt.AlignVCenter)
                rect = QRect(24, 28, lane_w - 48,
                             MOSAIC_CANVAS_H - 56)
                flags = (Qt.AlignHCenter | align | Qt.TextWordWrap)
                # sombra leve p/ ler sobre foto clara ou escura
                p.setPen(QColor(0, 0, 0, 190))
                p.drawText(rect.translated(2, 2), flags, text)
                col = QColor(getattr(stage, "mosaic_panel_text_color",
                                     QColor(255, 255, 255)))
                p.setPen(col if col.isValid() else QColor(255, 255, 255))
                p.drawText(rect, flags, text)
            finally:
                p.end()
        stage.mosaic_panel_tile = tile
        stage.mosaic_panel_text_renders = int(
            getattr(stage, "mosaic_panel_text_renders", 0) or 0) + 1
        eng = getattr(self, "_mosaic_engine", None)
        if eng is not None:
            eng.set_static_tile(tile)
        if getattr(stage, "mosaic_on", False):
            self._mosaic_request_repaint()
        return tile

    def _mosaic_panel_changed(self, base=False):
        """Mudança no 3º espaço: re-renderiza só o necessário."""
        if base:
            self._mosaic_panel_render_base()
        self._mosaic_panel_render_text()
        self._mosaic_refresh_ui()

    def _mosaic_panel_pick(self):
        try:
            start = str(Path.home())
            cur = getattr(self.capture, "mosaic_panel_path", None)
            if cur:
                start = str(Path(str(cur)).parent)
            path, _ = QFileDialog.getOpenFileName(
                self, "Foto do 3º espaço do mosaico", start,
                "Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.gif);;"
                "Todos (*.*)")
        except Exception:
            path = ""
        if path:
            self._mosaic_panel_load(path)

    def _mosaic_panel_load(self, path, from_sequence=False):
        """Carrega a foto já reduzida (decodifica pequeno, 1x só)."""
        stage = self.capture
        try:
            path = str(Path(str(path)).resolve())
        except Exception:
            path = str(path)
        img = None
        cache = getattr(self, "_mosaic_panel_cache", None)
        if cache is not None and path in cache:
            img = cache[path]
        try:
            if img is not None and not img.isNull():
                raise RuntimeError("cache")
            reader = QImageReader(path)
            reader.setAutoTransform(True)
            size = reader.size()
            if size.isValid() and size.width() > 0 and size.height() > 0:
                # teto 2x o tile: detalhe de sobra p/ crop, decode leve
                scale = min(1.0, (MOSAIC_LANE_W * 2) / float(size.width()),
                            (MOSAIC_CANVAS_H * 2) / float(size.height()))
                if scale < 1.0:
                    reader.setScaledSize(QSize(
                        max(1, int(size.width() * scale)),
                        max(1, int(size.height() * scale))))
            img = reader.read()
        except RuntimeError:
            pass  # veio do cache
        except Exception:
            img = None
        if img is None or img.isNull():
            stage.mosaic_panel_error = "não foi possível abrir a foto"
            self._set_pvw_status(
                "Mosaico 3º espaço: não foi possível abrir a foto "
                "(tente JPG/PNG)")
            self._mosaic_refresh_ui()
            return False
        stage.mosaic_panel_path = path
        stage.mosaic_panel_image = img
        stage.mosaic_panel_error = ""
        if cache is not None:
            if len(cache) > 24:
                cache.clear()
            cache[path] = img
        if not from_sequence:
            # Foto… (uma só): vira foto estática, sequência de 1
            stage.mosaic_panel_paths = [path]
            stage.mosaic_panel_index = 0
        self._mosaic_panel_elapsed = 0
        self._mosaic_panel_changed(base=True)
        self._set_pvw_status(f"Mosaico foto: {Path(path).name}")
        return True

    def _mosaic_panel_clear(self):
        stage = self.capture
        stage.mosaic_panel_path = None
        stage.mosaic_panel_image = None
        stage.mosaic_panel_error = ""
        stage.mosaic_panel_paths = []
        stage.mosaic_panel_index = 0
        self._mosaic_panel_changed(base=True)

    def _mosaic_panel_pick_bg(self):
        stage = self.capture
        col = QColorDialog.getColor(
            QColor(getattr(stage, "mosaic_panel_bg", QColor(16, 24, 48))),
            self, "Cor de fundo do 3º espaço")
        if col.isValid():
            self._mosaic_panel_set_bg(col)

    def _mosaic_panel_set_bg(self, col):
        col = QColor(col)
        if not col.isValid():
            return
        self.capture.mosaic_panel_bg = col
        self._mosaic_panel_changed(base=True)

    def _mosaic_panel_pick_text_color(self):
        stage = self.capture
        col = QColorDialog.getColor(
            QColor(getattr(stage, "mosaic_panel_text_color",
                           QColor(255, 255, 255))),
            self, "Cor do texto do 3º espaço")
        if col.isValid():
            self._mosaic_panel_set_text_color(col)

    def _mosaic_panel_set_text_color(self, col):
        col = QColor(col)
        if not col.isValid():
            return
        self.capture.mosaic_panel_text_color = col
        self._mosaic_panel_changed(base=False)

    def _mosaic_panel_text_changed(self):
        """Texto dinâmico: digita e muda na hora (render cacheado)."""
        try:
            text = self.edit_mosaic_panel_text.toPlainText()
        except Exception:
            return
        if text == getattr(self.capture, "mosaic_panel_text", ""):
            return
        self.capture.mosaic_panel_text = text
        self._mosaic_panel_render_text()

    def _mosaic_panel_font_delta(self, delta):
        stage = self.capture
        stage.mosaic_panel_font = max(16, min(180, int(
            getattr(stage, "mosaic_panel_font", 54) or 54) + int(delta)))
        self._mosaic_panel_changed(base=False)

    def _mosaic_panel_fit_changed(self, *_):
        fit = self.combo_mosaic_panel_fit.currentData() or "crop"
        self.capture.mosaic_panel_fit = fit
        self._mosaic_panel_changed(base=True)

    def _mosaic_panel_align_changed(self, *_):
        align = self.combo_mosaic_panel_align.currentData() or "middle"
        self.capture.mosaic_panel_align = align
        self._mosaic_panel_changed(base=False)


    def _mosaic_space_setup_row(self, space):
        """Linha de setup de UMA vertical: posição ◀ ▶ + ligada.

        v1.7.0: trocar a vertical de lugar (incl. a de foto) e
        desligar qualquer uma — 2 na tela ou 1 em tela cheia.
        """
        names = {0: "Vídeo 1", 1: "Vídeo 2", 2: "Foto/texto"}
        row = QHBoxLayout()
        row.setSpacing(4)
        lbl = QLabel(f"Vertical {names[space]}")
        lbl.setStyleSheet("color:#8FB8D8; font-size:11px; font-weight:800;")
        btn_left = QPushButton("◀")
        btn_left.setFixedWidth(36)
        btn_left.setToolTip(f"Mover a vertical {names[space]} para a esquerda")
        btn_right = QPushButton("▶")
        btn_right.setFixedWidth(36)
        btn_right.setToolTip(f"Mover a vertical {names[space]} para a direita")
        lbl_pos = QLabel("")
        lbl_pos.setStyleSheet("color:#B0C8D8; font-size:11px;")
        chk = QCheckBox("Ligada na tela")
        chk.setChecked(True)
        chk.setToolTip(
            "Desligar esta vertical: as outras dividem a tela "
            "(2 verticais = metade cada; 1 = tela cheia)")
        row.addWidget(lbl)
        row.addWidget(btn_left)
        row.addWidget(btn_right)
        row.addWidget(lbl_pos, 1)
        row.addWidget(chk)
        # listas indexadas pelo espaço (0,1,2) — a linha do 3º
        # espaço é criada depois das dos vídeos, na ordem certa
        while len(self._mosaic_chks_visible) <= space:
            self._mosaic_chks_visible.append(None)
            self._mosaic_lbls_pos.append(None)
        self._mosaic_chks_visible[space] = chk
        self._mosaic_lbls_pos[space] = lbl_pos
        btn_left.clicked.connect(
            lambda _=False, sp=space: self._mosaic_move_space(sp, -1))
        btn_right.clicked.connect(
            lambda _=False, sp=space: self._mosaic_move_space(sp, 1))
        chk.toggled.connect(
            lambda on, sp=space: self._mosaic_set_visible(sp, on))
        return row

    def _mosaic_apply_layout(self):
        """Aplica ordem/visibilidade no motor + tile da foto.

        A largura de cada vertical muda (426/639/1278): o motor
        reconverte os vídeos do último frame e a foto é
        re-renderizada 1x na largura nova — sem distorcer e sem
        travar (nada disso roda por frame).
        """
        stage = self.capture
        self._mosaic_normalize_state()
        eng = self._mosaic_engine_ensure()
        widths = eng.set_layout(stage.mosaic_order, stage.mosaic_visible)
        stage.mosaic_space_w = list(widths)
        # foto/texto na largura nova (cache, 1 render)
        self._mosaic_panel_render_base()
        self._mosaic_panel_render_text()
        if stage.mosaic_on:
            self._mosaic_request_repaint()
        self._mosaic_refresh_ui()
        shown = [sp for sp in stage.mosaic_order
                 if stage.mosaic_visible[sp]]
        names = {0: "Vídeo 1", 1: "Vídeo 2", 2: "Foto/texto"}
        self._set_pvw_status(
            "Mosaico: " + " | ".join(names[sp] for sp in shown)
            + (" (tela cheia)" if len(shown) == 1 else ""))

    def _mosaic_move_space(self, space, delta):
        stage = self.capture
        order = list(stage.mosaic_order)
        try:
            pos = order.index(space)
        except ValueError:
            return
        new = pos + int(delta)
        if new < 0 or new >= len(order):
            return
        order[pos], order[new] = order[new], order[pos]
        stage.mosaic_order = order
        self._mosaic_apply_layout()

    def _mosaic_set_visible(self, space, on):
        stage = self.capture
        visible = list(stage.mosaic_visible)
        visible[space] = bool(on)
        if not any(visible):
            # pelo menos 1 vertical na tela: desfaz e avisa
            visible[space] = True
            try:
                chk = self._mosaic_chks_visible[space]
                chk.blockSignals(True)
                chk.setChecked(True)
                chk.blockSignals(False)
            except Exception:
                pass
            self._set_pvw_status(
                "Mosaico: pelo menos 1 vertical precisa ficar ligada")
            return
        stage.mosaic_visible = visible
        self._mosaic_apply_layout()

    # ----- v1.7.0: fila individual de cada insert de vídeo -----
    def _mosaic_queue_add(self, i):
        try:
            start = str(Path.home())
            cur = self.capture.mosaic_paths[i]
            if cur:
                start = str(Path(str(cur)).parent)
            paths, _ = QFileDialog.getOpenFileNames(
                self, f"Vários vídeos em sequência — vertical {i + 1}", start,
                "Vídeos (*.mp4 *.mov *.mkv *.webm *.avi *.m4v);;"
                "Todos (*.*)")
        except Exception:
            paths = []
        if paths:
            self._mosaic_queue_add_paths(i, paths)

    def _mosaic_queue_add_paths(self, i, paths):
        """Acrescenta à fila do insert i (sem bloquear a GUI)."""
        stage = self.capture
        added = 0
        for path in paths or []:
            try:
                path = str(Path(str(path)).resolve())
            except Exception:
                path = str(path)
            if Path(path).is_file() and path not in stage.mosaic_queues[i]:
                stage.mosaic_queues[i].append(path)
                added += 1
        if not added:
            self._mosaic_refresh_ui()
            return 0
        if len(stage.mosaic_queues[i]) > 1 and \
                stage.mosaic_queue_modes[i] == "one":
            stage.mosaic_queue_modes[i] = "queue_loop"
        if not stage.mosaic_paths[i]:
            stage.mosaic_queue_index[i] = 0
            self._mosaic_load(i, stage.mosaic_queues[i][0], play=True)
        elif stage.mosaic_paths[i] in stage.mosaic_queues[i]:
            stage.mosaic_queue_index[i] = stage.mosaic_queues[i].index(
                stage.mosaic_paths[i])
            if not stage.mosaic_playing[i]:
                # escolheu a sequência: já começa a tocar em ordem
                self._mosaic_load(
                    i, stage.mosaic_paths[i], play=True, keep_audio=True)
        self._mosaic_apply_loop()
        self._mosaic_refresh_ui()
        _n = len(stage.mosaic_queues[i])
        self._set_pvw_status(
            f"Vertical {i + 1}: "
            + ("dois vídeos em loop na sequência" if _n == 2 else
               f"{_n} vídeos em loop na sequência" if _n > 2 else
               "somente um vídeo em loop"))
        return added

    def _mosaic_queue_mode_changed(self, i):
        try:
            mode = self._mosaic_combos_mode[i].currentData() or "one"
        except Exception:
            mode = "one"
        self.capture.mosaic_queue_modes[i] = mode
        self._mosaic_apply_loop()
        self._mosaic_refresh_ui()

    def _mosaic_queue_step(self, i, delta):
        stage = self.capture
        queue = stage.mosaic_queues[i]
        if len(queue) < 2:
            self._set_pvw_status(
                f"Vertical {i + 1}: somente um vídeo — use "
                "＋ Vários vídeos para tocar em sequência")
            return
        idx = (stage.mosaic_queue_index[i] + int(delta)) % len(queue)
        stage.mosaic_queue_index[i] = idx
        # trocar dentro da fila mantém o som ajustado da vertical
        self._mosaic_load(i, queue[idx], play=True, keep_audio=True)

    def _mosaic_queue_clear(self, i):
        stage = self.capture
        cur = stage.mosaic_paths[i]
        stage.mosaic_queues[i] = [cur] if cur else []
        stage.mosaic_queue_index[i] = 0
        stage.mosaic_queue_modes[i] = "one"
        self._mosaic_apply_loop()
        self._mosaic_refresh_ui()

    def _mosaic_queue_advance(self, i):
        """Fim de um vídeo da fila: próximo em sequência."""
        stage = self.capture
        queue = stage.mosaic_queues[i]
        mode = stage.mosaic_queue_modes[i]
        if mode == "one" or len(queue) < 2:
            return False
        idx = stage.mosaic_queue_index[i] + 1
        if idx >= len(queue):
            if mode != "queue_loop":
                return False  # fila 1x: para no último
            idx = 0
        stage.mosaic_queue_index[i] = idx
        # sem delay e mantendo o último frame na tela até o
        # próximo abrir: a troca não pisca preto (pré-carga
        # visual; abrir outro decoder em paralelo pesava mais)
        self._mosaic_load(i, queue[idx], play=True, delay_ms=0,
                          keep_audio=True, keep_frame=True)
        return True

    # ----- v1.7.0: sequência de fotos da vertical 3 -----
    def _mosaic_panel_pick_multi(self):
        try:
            start = str(Path.home())
            cur = getattr(self.capture, "mosaic_panel_path", None)
            if cur:
                start = str(Path(str(cur)).parent)
            paths, _ = QFileDialog.getOpenFileNames(
                self, "Fotos da sequência da vertical 3", start,
                "Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.gif);;"
                "Todos (*.*)")
        except Exception:
            paths = []
        if paths:
            self._mosaic_panel_set_paths(paths)

    def _mosaic_panel_set_paths(self, paths):
        stage = self.capture
        clean = []
        for path in paths or []:
            try:
                path = str(Path(str(path)).resolve())
            except Exception:
                path = str(path)
            if Path(path).is_file() and path not in clean:
                clean.append(path)
        if not clean:
            return False
        stage.mosaic_panel_paths = clean
        stage.mosaic_panel_index = 0
        stage.mosaic_panel_playing = True
        ok = self._mosaic_panel_load(clean[0], from_sequence=True)
        self._set_pvw_status(
            f"Mosaico foto: {len(clean)} foto(s) em sequência "
            f"({stage.mosaic_panel_interval}s cada)"
            if len(clean) > 1 else "Mosaico foto: 1 foto estática")
        self._mosaic_refresh_ui()
        return ok

    def _mosaic_panel_interval_changed(self, v):
        self.capture.mosaic_panel_interval = max(1, min(10, int(v)))

    def _mosaic_panel_seq_toggle(self):
        stage = self.capture
        stage.mosaic_panel_playing = not bool(
            stage.mosaic_panel_playing)
        self._mosaic_refresh_ui()

    def _mosaic_panel_step(self, delta):
        stage = self.capture
        paths = stage.mosaic_panel_paths
        if len(paths) < 2:
            return
        idx = (stage.mosaic_panel_index + int(delta)) % len(paths)
        stage.mosaic_panel_index = idx
        self._mosaic_panel_load(paths[idx], from_sequence=True)
        self._mosaic_refresh_ui()

    def _mosaic_panel_slideshow_tick(self):
        """1x/s: avança a foto quando o intervalo vence.

        Só com mosaico ligado, vertical visível, sequência
        tocando e >1 foto — desligado/pausado, custo zero.
        A foto nova é decodificada reduzida e cacheada (1x).
        """
        try:
            stage = self.capture
            if not (stage.mosaic_on and stage.mosaic_visible[2]
                    and stage.mosaic_panel_playing
                    and len(stage.mosaic_panel_paths) > 1):
                self._mosaic_panel_elapsed = 0
                return
            self._mosaic_panel_elapsed = int(
                getattr(self, "_mosaic_panel_elapsed", 0) or 0) + 1
            if self._mosaic_panel_elapsed >= max(
                    1, int(stage.mosaic_panel_interval or 5)):
                self._mosaic_panel_elapsed = 0
                self._mosaic_panel_step(1)
        except Exception:
            pass

    def _mosaic_refresh_ui(self):
        """Atualiza rótulos/botões do mosaico conforme o estado real."""
        stage = self.capture
        try:
            for i in range(MOSAIC_LANES):
                lbl = self._mosaic_lbls[i]
                path = stage.mosaic_paths[i]
                err = stage.mosaic_errors[i]
                if err:
                    lbl.setText(f"{i + 1}: erro — {err}")
                elif path:
                    lbl.setText(f"{i + 1}: {Path(str(path)).name}")
                else:
                    lbl.setText(f"{i + 1}: (nenhum vídeo)")
                lbl.setToolTip(str(path or ""))
                self._mosaic_btns_play[i].setText(
                    "⏸" if stage.mosaic_playing[i] else "▶")
                # v1.7.0: posição na fila + modo + ligada/posição
                _q = stage.mosaic_queues[i]
                if path and len(_q) > 1:
                    lbl.setText(
                        f"{i + 1}: {Path(str(path)).name} "
                        f"({stage.mosaic_queue_index[i] + 1}/{len(_q)})")
                try:
                    _combo = self._mosaic_combos_mode[i]
                    # v1.7.1: nome pela quantidade real da sequência
                    _combo.setItemText(
                        1, "Dois vídeos em loop na sequência"
                        if len(_q) == 2 else
                        "Vários vídeos em loop na sequência")
                    _mode = stage.mosaic_queue_modes[i]
                    if _combo.currentData() != _mode:
                        _combo.blockSignals(True)
                        for _j in range(_combo.count()):
                            if _combo.itemData(_j) == _mode:
                                _combo.setCurrentIndex(_j)
                                break
                        _combo.blockSignals(False)
                except Exception:
                    pass
            for _sp in range(MOSAIC_SPACES):
                try:
                    _chk = self._mosaic_chks_visible[_sp]
                    if _chk is not None and \
                            _chk.isChecked() != stage.mosaic_visible[_sp]:
                        _chk.blockSignals(True)
                        _chk.setChecked(stage.mosaic_visible[_sp])
                        _chk.blockSignals(False)
                    _pos = stage.mosaic_order.index(_sp) + 1
                    _lbl_pos = self._mosaic_lbls_pos[_sp]
                    if _lbl_pos is not None:
                        _lbl_pos.setText(
                            f"posição {_pos}"
                            + ("" if stage.mosaic_visible[_sp]
                               else " · desligada"))
                except Exception:
                    pass
            # v1.6.1: 3º espaço
            if hasattr(self, "_mosaic_panel_lbl"):
                _pp = getattr(stage, "mosaic_panel_path", None)
                _pe = getattr(stage, "mosaic_panel_error", "")
                if _pe:
                    self._mosaic_panel_lbl.setText(f"3: erro — {_pe}")
                elif _pp:
                    _np = len(stage.mosaic_panel_paths)
                    self._mosaic_panel_lbl.setText(
                        f"3: {Path(str(_pp)).name}"
                        + (f" ({stage.mosaic_panel_index + 1}/{_np})"
                           if _np > 1 else ""))
                else:
                    self._mosaic_panel_lbl.setText("3: (foto/fundo/texto)")
                self._mosaic_panel_lbl.setToolTip(str(_pp or ""))
                _bg = QColor(getattr(stage, "mosaic_panel_bg",
                                     QColor(16, 24, 48)))
                _tc = QColor(getattr(stage, "mosaic_panel_text_color",
                                     QColor(255, 255, 255)))
                self.btn_mosaic_panel_bg.setStyleSheet(
                    f"background:{_bg.name()}; color:"
                    f"{'#000000' if _bg.lightness() > 140 else '#FFFFFF'};"
                    " font-weight:800; border:1px solid #5A7A90;")
                self.btn_mosaic_panel_text_color.setStyleSheet(
                    f"background:{_tc.name()}; color:"
                    f"{'#000000' if _tc.lightness() > 140 else '#FFFFFF'};"
                    " font-weight:800; border:1px solid #5A7A90;")
                self.lbl_mosaic_panel_font.setText(
                    str(int(getattr(stage, "mosaic_panel_font", 54))))
                try:
                    self.btn_mosaic_panel_seq_play.setText(
                        "⏸" if stage.mosaic_panel_playing else "▶")
                    if self.spin_mosaic_panel_interval.value() != \
                            stage.mosaic_panel_interval:
                        self.spin_mosaic_panel_interval.blockSignals(True)
                        self.spin_mosaic_panel_interval.setValue(
                            stage.mosaic_panel_interval)
                        self.spin_mosaic_panel_interval.blockSignals(False)
                except Exception:
                    pass
                _txt = str(getattr(stage, "mosaic_panel_text", "") or "")
                if self.edit_mosaic_panel_text.toPlainText() != _txt:
                    self.edit_mosaic_panel_text.blockSignals(True)
                    self.edit_mosaic_panel_text.setPlainText(_txt)
                    self.edit_mosaic_panel_text.blockSignals(False)
        except Exception:
            pass
        try:
            self._cap_composite_t = 0.0
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _mosaic_force_muted(self, i=None):
        """Áudio do mosaico nasce MUTADO por vídeo (v1.6.4).

        i=None muta os dois (ligar o mosaico); i=faixa muta só
        aquela (inserir/trocar o vídeo dela) — o outro vídeo
        mantém o som que o Alan ajustou. Ele sobe manualmente no
        Som 1/Som 2 debaixo de cada vídeo.
        """
        stage = self.capture
        lanes = range(MOSAIC_LANES) if i is None else (i,)
        for idx in lanes:
            stage.mosaic_muteds[idx] = True
            try:
                btn = self._mosaic_btns_mute[idx]
                btn.blockSignals(True)
                btn.setChecked(True)
                btn.setText("🔇")
                btn.blockSignals(False)
                self._mosaic_lbls_vol[idx].setText("mudo")
            except Exception:
                pass
        self._mosaic_apply_audio()

    def _mosaic_mute_changed(self, i, on):
        """Botão de mudo de UM vídeo (independente do outro)."""
        self.capture.mosaic_muteds[i] = bool(on)
        try:
            self._mosaic_btns_mute[i].setText("🔇" if on else "🔊")
            self._mosaic_lbls_vol[i].setText(
                "mudo" if on else f"{self.capture.mosaic_volumes[i]}%")
        except Exception:
            pass
        self._mosaic_apply_audio()

    def _mosaic_volume_changed(self, i, v):
        """Volume de UM vídeo (independente do outro)."""
        v = int(v)
        self.capture.mosaic_volumes[i] = v
        if v > 0 and self.capture.mosaic_muteds[i]:
            # subir o volume deste vídeo = querer ouvir ESTE: desmuta
            # só ele (o outro continua como estava)
            try:
                self._mosaic_btns_mute[i].setChecked(False)
            except Exception:
                self.capture.mosaic_muteds[i] = False
        if v <= 0:
            self._mosaic_force_muted(i)
            return
        try:
            self._mosaic_lbls_vol[i].setText(f"{v}%")
        except Exception:
            pass
        self._mosaic_apply_audio()

    def _mosaic_request_repaint(self):
        """Coalesce: no máx. 1 redesenho por ciclo do motor (~30/s)."""
        try:
            if not self._mosaic_repaint_timer.isActive():
                self._mosaic_repaint_timer.start()
        except Exception:
            self._request_cap_repaint()

    def _mosaic_do_repaint(self):
        try:
            if hasattr(self, "preview_capture") and self.preview_capture:
                # PVW meia taxa com telão aberto (v1.7.4)
                self._pvw_alt = not getattr(self, "_pvw_alt", False)
                if not getattr(self, "capture_outputs", None) \
                        or self._pvw_alt:
                    self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _mosaic_set_enabled(self, on):
        stage = self.capture
        stage.mosaic_on = bool(on)
        if stage.mosaic_on:
            self._mosaic_engine_ensure().set_enabled(True)
            self._mosaic_force_muted()  # nasce mutado ao ligar
            # câmera não compete por CPU enquanto o mosaico ocupa a cena
            try:
                if getattr(self, "_cam_sink", None) is not None:
                    self._cam_sink.setActive(False)
            except Exception:
                pass
            for i in range(MOSAIC_LANES):
                try:
                    if self._mosaic_sinks[i] is not None:
                        self._mosaic_sinks[i].setActive(True)
                    if (self._mosaic_players[i] is not None
                            and stage.mosaic_playing[i]):
                        self._mosaic_players[i].play()
                except Exception:
                    pass
            # não duplicar áudio: pausa os vídeos atuais da captura
            # (configurações intactas; é só o play que para).
            try:
                if getattr(stage, "bg_playing", False):
                    self._toggle_video1_play()
            except Exception:
                pass
            try:
                if getattr(stage, "vid2_playing", False):
                    self._toggle_video2_play()
            except Exception:
                pass
            self._set_pvw_status(
                "Mosaico LIGADO no Monitor B (Vídeo 1 | Vídeo 2 | foto/texto) "
                "(desligue para voltar à câmera/fundo de antes)")
        else:
            if getattr(self, "_mosaic_engine", None) is not None:
                self._mosaic_engine.set_enabled(False)
            self._mosaic_pause_all()
            try:  # devolve a câmera como estava
                if (getattr(self, "_cam_sink", None) is not None
                        and getattr(stage, "camera_on", False)):
                    self._cam_sink.setActive(True)
            except Exception:
                pass
            self._set_pvw_status("Mosaico desligado — Monitor B como antes")
        self._mosaic_refresh_ui()

    def _mosaic_pick(self, i):
        try:
            start = str(Path.home())
            cur = self.capture.mosaic_paths[i]
            if cur:
                start = str(Path(str(cur)).parent)
            path, _ = QFileDialog.getOpenFileName(
                self, f"Vídeo {i + 1} do mosaico", start,
                "Vídeos (*.mp4 *.mov *.mkv *.webm *.avi *.m4v);;Todos (*.*)")
        except Exception:
            path = ""
        if path:
            self._mosaic_load(i, path, play=True)

    def _mosaic_load(self, i, path, play=False, delay_ms=20,
                     keep_audio=False, keep_frame=False):
        """Agenda a abertura do vídeo da faixa i SEM bloquear a interface.

        Validar é instantâneo; criar player/abrir o arquivo vai para
        um timer (escalonado entre as 2 faixas). Áudio nasce MUTADO.
        """
        stage = self.capture
        if not QT_PLAYER_OK or QMediaPlayer is None:
            self._mosaic_stop_player(i, destroy=True)
            stage.mosaic_paths[i] = None
            stage.mosaic_frames[i] = None
            stage.mosaic_errors[i] = "player de vídeo indisponível"
            if getattr(self, "_mosaic_engine", None) is not None:
                self._mosaic_engine_set_lane(i, False)
            self._mosaic_refresh_ui()
            return False
        try:
            path = str(Path(str(path)).resolve())
        except Exception:
            path = str(path)
        if not Path(path).is_file():
            self._mosaic_stop_player(i, destroy=True)
            stage.mosaic_paths[i] = None
            stage.mosaic_frames[i] = None
            stage.mosaic_errors[i] = "arquivo não encontrado"
            if getattr(self, "_mosaic_engine", None) is not None:
                self._mosaic_engine_set_lane(i, False)
            self._mosaic_refresh_ui()
            return False
        self._mosaic_stop_player(i, destroy=True)
        stage.mosaic_paths[i] = path
        # v1.7.0: sincroniza com a fila deste insert — vídeo de
        # fora da fila (Escolher…) vira a fila de um só
        if path in stage.mosaic_queues[i]:
            stage.mosaic_queue_index[i] = \
                stage.mosaic_queues[i].index(path)
        else:
            stage.mosaic_queues[i] = [path]
            stage.mosaic_queue_index[i] = 0
            stage.mosaic_queue_modes[i] = "one"
        if not keep_frame:
            stage.mosaic_frames[i] = None
        stage.mosaic_errors[i] = ""
        stage.mosaic_heavy[i] = False
        self._mosaic_heavy_warned[i] = False
        stage.mosaic_playing[i] = bool(play)
        self._mosaic_prev_pos[i] = 0
        self._mosaic_end_guard[i] = None
        self._mosaic_engine_set_lane(i, True)
        if not keep_audio:
            self._mosaic_force_muted(i)  # nasce mutado (só ele)
        self._mosaic_load_seq[i] += 1
        seq = self._mosaic_load_seq[i]
        self._set_pvw_status(f"Mosaico vídeo {i + 1}: carregando {Path(path).name}…")
        self._mosaic_refresh_ui()
        QTimer.singleShot(
            max(0, int(delay_ms)),
            lambda idx=i, pth=path, pl=bool(play), sq=seq:
                self._mosaic_start_player(idx, pth, pl, sq))
        return True

    def _mosaic_start_player(self, i, path, play, seq):
        """Cria o player da faixa (chamado pelo timer, fora do clique)."""
        stage = self.capture
        if seq != self._mosaic_load_seq[i] or stage.mosaic_paths[i] != path:
            return  # trocou/removeu antes de abrir: abertura cancelada
        try:
            player = QMediaPlayer(self)
            sink = QVideoSink(self)
            player.setVideoSink(sink)
            audio = None
            try:
                if QAudioOutput is not None:
                    audio = QAudioOutput(self)
                    player.setAudioOutput(audio)
            except Exception:
                audio = None
            # DirectConnection: o callback roda na thread do backend
            # e só guarda o frame na mailbox do motor (microssegundos);
            # conversão/composição acontecem na thread do motor.
            sink.videoFrameChanged.connect(
                lambda frame, idx=i, sq=seq:
                    self._mosaic_submit_frame(idx, frame, sq),
                Qt.ConnectionType.DirectConnection)
            try:
                player.errorOccurred.connect(
                    lambda *a, idx=i, pl=player:
                        self._mosaic_on_error(idx)
                        if self._mosaic_players[idx] is pl else None)
            except Exception:
                pass
            try:
                player.mediaStatusChanged.connect(
                    lambda status, idx=i, pl=player:
                        self._mosaic_on_status(idx, status, pl))
            except Exception:
                pass
            try:
                # v1.7.1 rede de segurança: se o EndOfMedia não
                # disparar (backend Windows), a posição no fim
                # avança a sequência do mesmo jeito.
                player.positionChanged.connect(
                    lambda pos, idx=i, pl=player:
                        self._mosaic_on_position(idx, pos, pl))
            except Exception:
                pass
            self._mosaic_players[i] = player
            self._mosaic_prev_pos[i] = 0
            self._mosaic_started_t[i] = time.time()
            self._mosaic_sinks[i] = sink
            self._mosaic_audios[i] = audio
            self._mosaic_apply_audio()   # mutado (force_muted no load)
            self._mosaic_apply_loop()
            player.setSource(QUrl.fromLocalFile(path))
            if play:
                player.play()
                stage.mosaic_playing[i] = True
            else:
                player.pause()
                stage.mosaic_playing[i] = False
            self._set_pvw_status(f"Mosaico vídeo {i + 1}: {Path(path).name}")
        except Exception as e:
            stage.mosaic_errors[i] = "não foi possível abrir (use MP4 H.264)"
            stage.mosaic_playing[i] = False
            log_error("mosaic-load", e)
        self._mosaic_refresh_ui()

    def _mosaic_stop_player(self, i, destroy=False):
        try:
            self._mosaic_load_seq[i] += 1  # cancela abertura agendada
        except Exception:
            pass
        player = self._mosaic_players[i]
        if player is not None:
            try:
                player.pause()
            except Exception:
                pass
            if destroy:
                try:
                    player.stop()
                    player.setSource(QUrl())
                except Exception:
                    pass
                try:
                    player.deleteLater()
                except Exception:
                    pass
                self._mosaic_players[i] = None
                if self._mosaic_sinks[i] is not None:
                    try:
                        self._mosaic_sinks[i].deleteLater()
                    except Exception:
                        pass
                    self._mosaic_sinks[i] = None
                if self._mosaic_audios[i] is not None:
                    try:
                        self._mosaic_audios[i].deleteLater()
                    except Exception:
                        pass
                    self._mosaic_audios[i] = None
        self.capture.mosaic_playing[i] = False

    def _mosaic_clear(self, i):
        self._mosaic_stop_player(i, destroy=True)
        self.capture.mosaic_paths[i] = None
        self.capture.mosaic_queues[i] = []
        self.capture.mosaic_queue_index[i] = 0
        self.capture.mosaic_queue_modes[i] = "one"
        self.capture.mosaic_frames[i] = None
        self.capture.mosaic_errors[i] = ""
        self.capture.mosaic_heavy[i] = False
        if getattr(self, "_mosaic_engine", None) is not None:
            self._mosaic_engine_set_lane(i, False)
        self._mosaic_refresh_ui()

    def _mosaic_toggle(self, i):
        player = self._mosaic_players[i]
        if player is None:
            if self.capture.mosaic_paths[i]:
                self._mosaic_load(i, self.capture.mosaic_paths[i], play=True)
            else:
                self._set_pvw_status(f"Mosaico: escolha o vídeo {i + 1} primeiro")
            return
        if self.capture.mosaic_playing[i]:
            player.pause()
            self.capture.mosaic_playing[i] = False
        else:
            try:
                dur = int(player.duration() or 0)
                pos = int(player.position() or 0)
                if dur > 0 and pos >= max(0, dur - 120):
                    player.setPosition(0)
            except Exception:
                pass
            try:
                if self._mosaic_sinks[i] is not None:
                    self._mosaic_sinks[i].setActive(True)
            except Exception:
                pass
            player.play()
            self.capture.mosaic_playing[i] = True
        self._mosaic_refresh_ui()

    def _mosaic_play_all(self):
        for i in range(MOSAIC_LANES):
            if self._mosaic_players[i] is not None and not self.capture.mosaic_playing[i]:
                self._mosaic_toggle(i)
            elif self._mosaic_players[i] is None and self.capture.mosaic_paths[i]:
                # escalona a abertura das 2 faixas (não trava a GUI)
                self._mosaic_load(i, self.capture.mosaic_paths[i],
                                  play=True, delay_ms=20 + i * 250)
        self._mosaic_refresh_ui()

    def _mosaic_pause_all(self):
        for i in range(MOSAIC_LANES):
            if self._mosaic_players[i] is not None:
                try:
                    self._mosaic_players[i].pause()
                except Exception:
                    pass
            self.capture.mosaic_playing[i] = False
        self._mosaic_refresh_ui()

    def _mosaic_apply_audio(self):
        """Volume/mudo de cada vídeo, independente (v1.6.4)."""
        stage = self.capture
        for i, audio in enumerate(self._mosaic_audios):
            if audio is None:
                continue
            try:
                vol = max(0, min(100, int(
                    stage.mosaic_volumes[i] or 0))) / 100.0
                audio.setVolume(vol)
                audio.setMuted(bool(stage.mosaic_muteds[i]))
            except Exception:
                pass

    def _mosaic_apply_loop(self):
        """v1.7.2: NUNCA loop nativo no mosaico — sempre Once.

        Causa do relato do Alan (sequência/loop não repetia no
        Windows): com setLoops(Infinite) o backend Media
        Foundation reinicia o vídeo sozinho, NUNCA dispara
        EndOfMedia, e a posição salta do fim para o início entre
        duas notificações — pulando o limiar (dur-160) da rede
        de segurança. Pior: trocar para a fila com o vídeo já
        tocando chamava setLoops(Once) num player que já estava
        em loop nativo, e o backend nem sempre aceita a troca
        em reprodução. Agora quem repete/avança é o programa:
        fim de mídia + watchdog de posição (_mosaic_watchdog),
        nos dois modos (um só em loop e vários em sequência).
        """
        for player in self._mosaic_players:
            if player is None:
                continue
            try:
                player.setLoops(QMediaPlayer.Loops.Once)
            except Exception:
                pass

    def _mosaic_on_error(self, i):
        try:
            err = ""
            player = self._mosaic_players[i]
            if player is not None:
                err = str(player.errorString() or "")
            self.capture.mosaic_errors[i] = (
                "erro ao reproduzir — tente MP4 (H.264)")
            self.capture.mosaic_playing[i] = False
            log_error("mosaic-error", text=f"faixa {i + 1}: {err}")
            self._set_pvw_status(
                f"Mosaico vídeo {i + 1}: erro ao reproduzir "
                "(os outros continuam)")
        except Exception:
            pass
        self._mosaic_refresh_ui()

    def _mosaic_on_status(self, i, status, player=None):
        # v1.7.1 CORREÇÃO: comparar o enum direto. A v1.7.0 fazia
        # int(status), que levanta TypeError no PySide6 e era
        # engolido pelo except — o fim do vídeo nunca avançava a
        # sequência nem entrava em loop (relato do Alan).
        try:
            end = getattr(QMediaPlayer.MediaStatus, "EndOfMedia", None)
            if status != end:
                return
            if player is not None and self._mosaic_players[i] is not player:
                return  # sinal velho do vídeo anterior: ignora
            self._mosaic_handle_end(i)
        except Exception as e:
            log_error("mosaic-end", e)
        self._mosaic_refresh_ui()

    def _mosaic_on_position(self, i, pos, player=None):
        """Rede de segurança do fim (posição/duração/wrap)."""
        try:
            stage = self.capture
            if not stage.mosaic_playing[i]:
                return
            if player is not None and self._mosaic_players[i] is not player:
                return  # posição do vídeo anterior: ignora
            player = self._mosaic_players[i]
            if player is None:
                return
            dur = int(player.duration() or 0)
            pos = int(pos or 0)
            prev = int(self._mosaic_prev_pos[i] or 0)
            self._mosaic_prev_pos[i] = pos
            if dur < 800:
                return
            # fim próximo (300 ms escondem a abertura do próximo)
            # OU posição voltou (wrap: backend reiniciou sozinho)
            if pos >= dur - 300 or (prev > dur - 1500
                                    and pos < prev - 800):
                self._mosaic_handle_end(i)
                self._mosaic_refresh_ui()
        except Exception:
            pass

    def _mosaic_watchdog(self):
        """v1.7.2: vigia o fim de cada vertical a cada 100 ms.

        Não depende de o backend avisar: lê posição/duração/
        estado direto do player. Detecta (a) posição no fim,
        (b) posição que voltou ao início (wrap de loop nativo
        residual), (c) player parado com a posição no fim.
        Custo: 2 leituras baratas por tick, só com vídeo
        tocando; parado/desligado, retorna na hora.
        """
        try:
            stage = self.capture
            if not getattr(stage, "mosaic_on", False):
                return
            now = time.time()
            for i in range(MOSAIC_LANES):
                player = self._mosaic_players[i]
                if player is None or not stage.mosaic_playing[i]:
                    continue
                if now - float(self._mosaic_started_t[i] or 0) < 0.6:
                    continue  # acabou de abrir: duração instável
                try:
                    dur = int(player.duration() or 0)
                    pos = int(player.position() or 0)
                except Exception:
                    continue
                if dur < 800:
                    continue
                prev = int(self._mosaic_prev_pos[i] or 0)
                self._mosaic_prev_pos[i] = pos
                ended = pos >= dur - 300
                wrapped = prev > dur - 1500 and pos < prev - 800
                stopped_at_end = False
                if not ended and not wrapped:
                    try:
                        stopped = (
                            player.playbackState()
                            == QMediaPlayer.PlaybackState.StoppedState)
                    except Exception:
                        stopped = False
                    stopped_at_end = stopped and pos >= dur - 800
                if ended or wrapped or stopped_at_end:
                    if self._mosaic_handle_end(i):
                        self._mosaic_refresh_ui()
        except Exception:
            pass

    def _mosaic_handle_end(self, i):
        """Fim de um vídeo: próximo da sequência / loop / para."""
        stage = self.capture
        player = self._mosaic_players[i]
        if player is None:
            return False
        # anti-duplo: EndOfMedia + posição podem chegar juntos
        key = (stage.mosaic_paths[i], stage.mosaic_queue_index[i],
               stage.mosaic_queue_modes[i])
        now = time.time()
        guard = self._mosaic_end_guard[i]
        if guard is not None and guard[0] == key and now - guard[1] < 0.45:
            return False
        self._mosaic_end_guard[i] = (key, now)
        if self._mosaic_queue_advance(i):
            return True
        if (stage.mosaic_queue_modes[i] == "one"
                and bool(getattr(stage, "mosaic_loop", True))):
            self._mosaic_prev_pos[i] = 0
            self._mosaic_started_t[i] = time.time()
            try:
                player.setPosition(0)
                player.play()
            except Exception:
                self._mosaic_load(i, stage.mosaic_paths[i],
                                  play=True, keep_audio=True)
            stage.mosaic_playing[i] = True
            return True
        stage.mosaic_playing[i] = False
        try:
            player.pause()
        except Exception:
            pass
        return False


    def _slide_to_canvas(self, pix):
        """Padroniza em 1920×1080 (fit/contain) — cabe inteira, não estoura o telão."""
        if pix is None or pix.isNull():
            return None
        out = QPixmap(CANVAS_W, CANVAS_H)
        out.fill(QColor(0, 0, 0))
        pw, ph = max(1, pix.width()), max(1, pix.height())
        # se a fonte for enorme, reduz antes do fit (qualidade + memória)
        max_side = max(CANVAS_W, CANVAS_H)  # 1920
        if max(pw, ph) > max_side * 2:
            if pw >= ph:
                pix = pix.scaledToWidth(max_side * 2, Qt.SmoothTransformation)
            else:
                pix = pix.scaledToHeight(max_side * 2, Qt.SmoothTransformation)
            pw, ph = max(1, pix.width()), max(1, pix.height())
        ar = pw / float(ph)
        canvas_ar = CANVAS_W / float(CANVAS_H)
        # FIT (contain): imagem inteira dentro de 1920×1080, faixas pretas se precisar
        if ar > canvas_ar:
            dw = CANVAS_W
            dh = max(1, int(round(dw / ar)))
        else:
            dh = CANVAS_H
            dw = max(1, int(round(dh * ar)))
        # nunca maior que o canvas
        dw = min(dw, CANVAS_W)
        dh = min(dh, CANVAS_H)
        x = (CANVAS_W - dw) // 2
        y = (CANVAS_H - dh) // 2
        p = QPainter(out)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.drawPixmap(QRect(x, y, dw, dh), pix)
        p.end()
        return out

    def _slide_cached(self, path):
        """Carrega e cacheia slide já padronizado em 1920×1080 (fit)."""
        cache = getattr(self.capture, "slide_cache", None)
        if cache is None:
            self.capture.slide_cache = {}
            cache = self.capture.slide_cache
        key = str(path)
        if key in cache and cache[key] is not None and not cache[key].isNull():
            return cache[key]
        pix = QPixmap(key)
        if pix.isNull():
            return None
        # normaliza resolução de entrada (máx. 1920 no lado maior)
        pw, ph = pix.width(), pix.height()
        if pw > CANVAS_W or ph > CANVAS_H:
            pix = pix.scaled(
                CANVAS_W, CANVAS_H,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
        framed = self._slide_to_canvas(pix)
        if framed is not None and not framed.isNull():
            # garante tamanho exato do canvas de saída
            if framed.width() != CANVAS_W or framed.height() != CANVAS_H:
                fixed = QPixmap(CANVAS_W, CANVAS_H)
                fixed.fill(QColor(0, 0, 0))
                pp = QPainter(fixed)
                pp.drawPixmap(
                    (CANVAS_W - framed.width()) // 2,
                    (CANVAS_H - framed.height()) // 2,
                    framed,
                )
                pp.end()
                framed = fixed
            cache[key] = framed
            # limita cache (evita RAM estourar com muitas fotos)
            if len(cache) > 40:
                try:
                    oldest = next(iter(cache))
                    if oldest != key:
                        del cache[oldest]
                except Exception:
                    pass
        return framed

    def _slide_compose_frame(self, t=None):
        """Gera um único pixmap do crossfade (anti-pisca)."""
        stage = self.capture
        cur = stage.image
        if cur is None or cur.isNull():
            return None
        fading = bool(getattr(stage, "slide_fading", False))
        prev = getattr(stage, "slide_prev", None)
        if not fading or prev is None or prev.isNull():
            stage.slide_frame = cur
            return cur
        if t is None:
            t = float(getattr(stage, "slide_fade", 1.0) or 1.0)
        t = max(0.0, min(1.0, float(t)))
        # ease
        te = t * t * (3.0 - 2.0 * t)
        out = QPixmap(CANVAS_W, CANVAS_H)
        out.fill(QColor(0, 0, 0))
        p = QPainter(out)
        p.setRenderHint(QPainter.SmoothPixmapTransform, True)
        # base = anterior (opacidade 1)
        p.setOpacity(1.0)
        p.drawPixmap(0, 0, CANVAS_W, CANVAS_H, prev)
        # topo = atual
        p.setOpacity(te)
        p.drawPixmap(0, 0, CANVAS_W, CANVAS_H, cur)
        p.end()
        stage.slide_frame = out
        return out

    def capture_load_slideshow(self):
        """Carrega lista de fotos para slideshow automático."""
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Lista de fotos (slideshow)",
            str(Path.home()),
            "Imagens (*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff);;Todos (*.*)",
        )
        if not paths:
            return
        self._stop_cap_bg_media()
        try:
            self._slide_timer.stop()
            self._slide_fade_timer.stop()
        except Exception:
            pass
        self.capture.slide_paths = list(paths)
        self.capture.slide_index = 0
        self.capture.slide_running = False
        self.capture.slide_cache = {}
        self.capture.slide_frame = None
        self.capture.slide_prev = None
        self.capture.slide_fading = False
        try:
            self.capture.slide_interval = int(self.combo_slide_sec.currentData() or 5)
        except Exception:
            self.capture.slide_interval = 5
        self.capture.bg_kind = "slideshow"
        self.capture.bg_playing = False
        self.capture.bg_path = paths[0]
        try:
            self.capture.slide_fade_ms = int(self.combo_slide_fade.currentData() or 600)
        except Exception:
            self.capture.slide_fade_ms = 600
        # pré-carrega as primeiras (evita engasgo na 1ª troca)
        for pth in paths[:3]:
            try:
                self._slide_cached(pth)
            except Exception:
                pass
        self._slideshow_show_index(0, with_fade=False)
        try:
            self.btn_slide_play.blockSignals(True)
            self.btn_slide_play.setChecked(False)
            self.btn_slide_play.setText("▶ slides")
            self.btn_slide_play.blockSignals(False)
        except Exception:
            pass
        self._set_pvw_status(f"Slideshow · {len(paths)} fotos · {self.capture.slide_interval}s")

    def _slideshow_show_index(self, i, with_fade=True):
        paths = getattr(self.capture, "slide_paths", None) or []
        if not paths:
            return
        i = int(i) % len(paths)
        path = paths[i]
        pix = self._slide_cached(path)
        if pix is None or pix.isNull():
            for k in range(1, len(paths)):
                j = (i + k) % len(paths)
                pix = self._slide_cached(paths[j])
                if pix is not None and not pix.isNull():
                    i = j
                    path = paths[j]
                    break
        if pix is None or pix.isNull():
            return
        try:
            ms = int(self.combo_slide_fade.currentData())
        except Exception:
            ms = int(getattr(self.capture, "slide_fade_ms", 600) or 0)
        ms = max(0, min(3000, ms))
        self.capture.slide_fade_ms = ms
        prev = self.capture.image
        use_fade = (
            with_fade
            and ms > 0
            and prev is not None
            and not prev.isNull()
        )
        self.capture.slide_index = i
        self.capture.bg_kind = "slideshow"
        self.capture.bg_path = path
        self.capture.show_image = True
        # pré-carrega o próximo enquanto o atual está na tela
        try:
            nxt = paths[(i + 1) % len(paths)]
            self._slide_cached(nxt)
        except Exception:
            pass
        if use_fade:
            try:
                self.capture.slide_prev = prev  # já é buffer 1080p do cache
            except Exception:
                self.capture.slide_prev = prev
            self.capture.image = pix
            self.capture.slide_fade = 0.0
            self.capture.slide_fading = True
            self._slide_fade_t0 = time.time()
            # 1º frame do fade já composto (sem frame preto)
            self._slide_compose_frame(0.0)
            try:
                self._slide_fade_timer.start()
            except Exception:
                pass
        else:
            self.capture.slide_prev = None
            self.capture.image = pix
            self.capture.slide_fade = 1.0
            self.capture.slide_fading = False
            self.capture.slide_frame = pix
            try:
                self._slide_fade_timer.stop()
            except Exception:
                pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _slideshow_fade_step(self):
        if not getattr(self.capture, "slide_fading", False):
            try:
                self._slide_fade_timer.stop()
            except Exception:
                pass
            return
        ms = max(1, int(getattr(self.capture, "slide_fade_ms", 600) or 600))
        t0 = float(getattr(self, "_slide_fade_t0", 0.0) or 0.0)
        elapsed = (time.time() - t0) * 1000.0
        t = max(0.0, min(1.0, elapsed / ms))
        self.capture.slide_fade = t
        # compõe ANTES do repaint (nunca mostra meio-estado vazio)
        self._slide_compose_frame(t)
        if t >= 1.0:
            self.capture.slide_fading = False
            self.capture.slide_prev = None
            self.capture.slide_fade = 1.0
            # frame final = imagem atual (estável)
            self.capture.slide_frame = self.capture.image
            try:
                self._slide_fade_timer.stop()
            except Exception:
                pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _slideshow_tick(self):
        if not getattr(self.capture, "slide_running", False):
            return
        # não troca no meio de um fade
        if getattr(self.capture, "slide_fading", False):
            return
        paths = getattr(self.capture, "slide_paths", None) or []
        if len(paths) < 1:
            return
        nxt = (int(self.capture.slide_index) + 1) % len(paths)
        self._slideshow_show_index(nxt, with_fade=True)

    def _toggle_slideshow(self, on):
        on = bool(on)
        paths = getattr(self.capture, "slide_paths", None) or []
        if on and not paths:
            self.capture_load_slideshow()
            paths = getattr(self.capture, "slide_paths", None) or []
            if not paths:
                try:
                    self.btn_slide_play.blockSignals(True)
                    self.btn_slide_play.setChecked(False)
                    self.btn_slide_play.blockSignals(False)
                except Exception:
                    pass
                return
        self.capture.slide_running = on
        self.capture.bg_playing = on
        try:
            sec = int(self.combo_slide_sec.currentData() or 5)
        except Exception:
            sec = 5
        sec = max(3, min(10, sec))
        self.capture.slide_interval = sec
        try:
            ms = int(self.combo_slide_fade.currentData() or 600)
        except Exception:
            ms = 600
        self.capture.slide_fade_ms = max(0, min(3000, ms))
        try:
            self._slide_timer.stop()
        except Exception:
            pass
        if on:
            # intervalo total = exposição + fade (mínimo = fade)
            gap = max(sec * 1000, int(self.capture.slide_fade_ms) + 200)
            self._slide_timer.setInterval(gap)
            self._slide_timer.start()
            self.btn_slide_play.setText("⏸ slides")
            self._set_pvw_status(
                f"Slideshow ▶ · {len(paths)} fotos · {sec}s · fade {self.capture.slide_fade_ms}ms"
            )
        else:
            self.btn_slide_play.setText("▶ slides")
            self._set_pvw_status("Slideshow ⏸")
            try:
                self._slide_fade_timer.stop()
            except Exception:
                pass
            self.capture.slide_fading = False

    def _on_slide_interval(self, *_):
        try:
            sec = int(self.combo_slide_sec.currentData() or 5)
        except Exception:
            sec = 5
        sec = max(3, min(10, sec))
        self.capture.slide_interval = sec
        if getattr(self.capture, "slide_running", False):
            try:
                gap = max(sec * 1000, int(getattr(self.capture, "slide_fade_ms", 0) or 0) + 200)
                self._slide_timer.setInterval(gap)
            except Exception:
                pass

    def _on_slide_fade_speed(self, *_):
        try:
            ms = int(self.combo_slide_fade.currentData() or 0)
        except Exception:
            ms = 600
        self.capture.slide_fade_ms = max(0, min(3000, ms))
        if getattr(self.capture, "slide_running", False):
            try:
                sec = int(getattr(self.capture, "slide_interval", 5) or 5)
                gap = max(sec * 1000, int(self.capture.slide_fade_ms) + 200)
                self._slide_timer.setInterval(gap)
            except Exception:
                pass

    def _footer_toggled(self, on):
        self.footer_active = bool(on)
        try:
            self.footer_text = self.edit_footer.toPlainText()
        except Exception:
            pass
        # só cronômetro
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass

    def _footer_text_changed(self):
        try:
            self.footer_text = self.edit_footer.toPlainText()
        except Exception:
            return
        # só PVW/telão do cronômetro — nunca captura
        if getattr(self, "footer_active", False):
            self.refresh_outputs()
            try:
                self.preview.update()
            except Exception:
                pass

    def _footer_font_changed(self, v):
        self.footer_font = int(v)
        try:
            nx, ny = clamp_norm_pos(self.footer_text or " ", self.footer_font, *self.pos_footer)
            self.pos_footer = (nx, ny)
        except Exception:
            pass
        if getattr(self, "footer_active", False):
            self.refresh_outputs()
            try:
                self.preview.update()
            except Exception:
                pass

    def _footer_pick_color(self):
        c = QColorDialog.getColor(QColor(self.footer_color), self, "Cor do texto PVW")
        if c.isValid():
            self.footer_color = c.name()
            self.btn_footer_color.setStyleSheet(
                f"background:{c.name()}; color:#111; font-weight:800; padding:2px 8px;"
            )
            if getattr(self, "footer_active", False):
                self.refresh_outputs()
                try:
                    self.preview.update()
                except Exception:
                    pass

    def _footer_cap_toggled(self, on):
        self.footer_cap_active = bool(on)
        try:
            self.footer_cap_text = self.edit_footer_cap.toPlainText()
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _footer_cap_text_changed(self):
        """Atualização leve enquanto digita — não repinta vídeo a cada tecla."""
        try:
            self.footer_cap_text = self.edit_footer_cap.toPlainText()
        except Exception:
            return
        code = str(getattr(self, "footer_cap_lang", "pt") or "pt")
        try:
            if not isinstance(self.footer_cap_texts, dict):
                self.footer_cap_texts = {}
            self.footer_cap_texts[code] = self.footer_cap_text
        except Exception:
            pass
        # marca edição em andamento (reduz carga do tick/vídeo)
        self._cap_text_edit_busy = True
        try:
            if getattr(self, "_cap_hist_timer", None) is None:
                self._cap_hist_timer = QTimer(self)
                self._cap_hist_timer.setSingleShot(True)
                self._cap_hist_timer.timeout.connect(
                    lambda: self._push_history("cap", str(getattr(self, "footer_cap_lang", "pt")), getattr(self, "footer_cap_text", ""))
                )
            self._cap_hist_timer.start(1500)
        except Exception:
            pass
        try:
            if getattr(self, "_mem_save_timer", None) is None:
                self._mem_save_timer = QTimer(self)
                self._mem_save_timer.setSingleShot(True)
                self._mem_save_timer.timeout.connect(self._save_text_memories)
            self._mem_save_timer.start(1200)
        except Exception:
            pass
        # ativa overlay sem repaint imediato pesado
        try:
            if (self.footer_cap_text or "").strip():
                self.footer_cap_active = True
                if hasattr(self, "chk_footer_cap"):
                    self.chk_footer_cap.blockSignals(True)
                    self.chk_footer_cap.setChecked(True)
                    self.chk_footer_cap.blockSignals(False)
        except Exception:
            pass
        # debounce de repaint (só PVW captura, telão com intervalo maior)
        try:
            if getattr(self, "_cap_text_paint_timer", None) is None:
                self._cap_text_paint_timer = QTimer(self)
                self._cap_text_paint_timer.setSingleShot(True)
                self._cap_text_paint_timer.timeout.connect(self._flush_cap_text_paint)
            self._cap_text_paint_timer.start(120)  # ~8 fps de texto
        except Exception:
            pass
        try:
            if getattr(self, "_cap_text_idle_timer", None) is None:
                self._cap_text_idle_timer = QTimer(self)
                self._cap_text_idle_timer.setSingleShot(True)
                self._cap_text_idle_timer.timeout.connect(self._cap_text_edit_idle)
            self._cap_text_idle_timer.start(400)
        except Exception:
            pass

    def _flush_cap_text_paint(self):
        """Repaint controlado após digitação (não a cada tecla)."""
        try:
            # só preview local — telão a cada 2º flush
            self.preview_capture.update()
            self._cap_text_paint_n = int(getattr(self, "_cap_text_paint_n", 0)) + 1
            if self._cap_text_paint_n % 2 == 0:
                for w in list(getattr(self, "capture_outputs", {}).values()):
                    try:
                        w.update()
                    except Exception:
                        pass
        except Exception:
            pass

    def _cap_text_edit_idle(self):
        self._cap_text_edit_busy = False
        try:
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _footer_cap_font_changed(self, v):
        self.footer_cap_font = int(v)
        try:
            nx, ny = clamp_norm_pos(
                self.footer_cap_text or " ", self.footer_cap_font, *self.pos_footer_cap
            )
            self.pos_footer_cap = (nx, ny)
        except Exception:
            pass
        if getattr(self, "footer_cap_active", False):
            try:
                self.preview_capture.update()
                for w in self.capture_outputs.values():
                    w.update()
            except Exception:
                pass

    def _footer_cap_pick_color(self):
        c = QColorDialog.getColor(QColor(self.footer_cap_color), self, "Cor do texto da captura")
        if c.isValid():
            self.footer_cap_color = c.name()
            self.btn_footer_cap_color.setStyleSheet(
                f"background:{c.name()}; color:#111; font-weight:800; padding:2px 8px;"
            )
            if getattr(self, "footer_cap_active", False):
                try:
                    self.preview_capture.update()
                    for w in self.capture_outputs.values():
                        w.update()
                except Exception:
                    pass


    def _footer_cap_style_changed(self, *_):
        try:
            self.footer_cap_family = self.combo_footer_cap_font.currentText() or "Segoe UI"
        except Exception:
            self.footer_cap_family = "Segoe UI"
        try:
            self.footer_cap_bold = bool(self.chk_footer_cap_bold.isChecked())
        except Exception:
            self.footer_cap_bold = True
        try:
            self.footer_cap_italic = bool(self.chk_footer_cap_italic.isChecked())
        except Exception:
            self.footer_cap_italic = False
        try:
            self.footer_cap_underline = bool(self.chk_footer_cap_underline.isChecked())
        except Exception:
            self.footer_cap_underline = False
        try:
            self.footer_cap_align = self.combo_footer_cap_align.currentData() or "center"
        except Exception:
            self.footer_cap_align = "center"
        if getattr(self, "footer_cap_active", False):
            try:
                self.preview_capture.update()
                for w in self.capture_outputs.values():
                    w.update()
            except Exception:
                pass


    def _loop_enabled(self):
        """Estado real do checkbox Loop vídeo."""
        try:
            if hasattr(self, "chk_bg_loop") and self.chk_bg_loop is not None:
                return bool(self.chk_bg_loop.isChecked())
        except Exception:
            pass
        return bool(getattr(self, "bg_video_loop", False))

    def _on_bg_loop_toggled(self, on):
        """Checkbox Loop vídeo: ON=repete · OFF=para no fim (fundo e item único)."""
        self.bg_video_loop = bool(on)
        try:
            self.bg_video_loop = self._loop_enabled()
        except Exception:
            pass
        # reaplica no player de FUNDO; no sobre usa regras da fila
        try:
            pl1 = getattr(self, "_cap_player", None)
            if pl1 is not None:
                self._force_player_loops(pl1, self.bg_video_loop)
        except Exception:
            pass
        try:
            pl2 = getattr(self, "_cap_player2", None)
            if pl2 is not None:
                self._apply_vid2_loop_from_mode(pl2)
        except Exception:
            pass
        # se desligou e está no fim, garante pause
        if not self.bg_video_loop:
            try:
                self._cap_video1_end_poll()
            except Exception:
                pass
        try:
            self._set_pvw_status(
                "Loop · ON (repete ao fim)" if self.bg_video_loop else "Loop · OFF (para ao fim)"
            )
        except Exception:
            pass

    def _force_player_loops(self, player, loop):
        """Força setLoops de forma agressiva (backends Qt variam)."""
        if player is None:
            return
        loop = bool(loop)
        # valores possíveis em PySide6
        candidates_on = []
        candidates_off = []
        try:
            candidates_on.append(QMediaPlayer.Loops.Infinite)
            candidates_off.append(QMediaPlayer.Loops.Once)
        except Exception:
            pass
        candidates_on += [-1, 0]
        candidates_off += [1]
        applied = False
        for val in (candidates_on if loop else candidates_off):
            try:
                player.setLoops(val)
                applied = True
                break
            except Exception:
                continue
        # status handler sempre
        try:
            player.mediaStatusChanged.disconnect(self._on_cap_player_status)
        except Exception:
            pass
        try:
            player.mediaStatusChanged.connect(self._on_cap_player_status)
        except Exception:
            pass
        return applied

    def _apply_cap_video_loop(self, player):
        """Aplica loop do checkbox ao player (fundo)."""
        if player is None:
            return
        loop = self._loop_enabled()
        self.bg_video_loop = loop
        self._force_player_loops(player, loop)

    def _cap_video1_end_poll(self):
        """Fallback: detecta fim do vídeo de fundo mesmo se EndOfMedia falhar."""
        try:
            pl = getattr(self, "_cap_player", None)
            if pl is None:
                return
            if not getattr(self.capture, "bg_playing", False):
                return
            if self._loop_enabled():
                return  # loop nativo ou status handler reinicia
            try:
                dur = int(pl.duration() or 0)
                pos = int(pl.position() or 0)
            except Exception:
                return
            if dur > 400 and pos >= max(0, dur - 150):
                try:
                    pl.pause()
                    pl.setPosition(max(0, dur - 30))
                except Exception:
                    pass
                self.capture.bg_playing = False
                try:
                    self._set_pvw_status("Vídeo · fim (loop off)")
                except Exception:
                    pass
                try:
                    self.preview_capture.update()
                except Exception:
                    pass
            # atualiza barra de timeline se houver fila
            try:
                self._update_timeline_progress()
            except Exception:
                pass
        except Exception:
            pass

    def _on_cap_volume(self, v):
        self.cap_volume = max(0, min(100, int(v)))
        try:
            self.lbl_cap_vol.setText(f"{self.cap_volume}%")
        except Exception:
            pass
        self._apply_volume_all()

    def _on_cap_mute(self, on):
        self.cap_muted = bool(on)
        try:
            self.btn_cap_mute.setText("🔇" if self.cap_muted else "🔊")
        except Exception:
            pass
        self._apply_volume_all()
        # reanexa/desliga áudio da câmera conforme mute
        try:
            if getattr(self, "capture", None) and getattr(self.capture, "camera_on", False):
                self._attach_capture_audio_input()
        except Exception:
            pass

    def _apply_volume_to_audio(self, audio):
        if audio is None:
            return
        try:
            vol = 0.0 if getattr(self, "cap_muted", False) else max(0.0, min(1.0, float(getattr(self, "cap_volume", 80)) / 100.0))
            audio.setVolume(vol)
        except Exception:
            pass
        try:
            audio.setMuted(bool(getattr(self, "cap_muted", False)))
        except Exception:
            pass

    def _player_audio(self, player):
        if player is None:
            return None
        try:
            a = getattr(player, "_amp_audio", None)
            if a is not None:
                return a
        except Exception:
            pass
        try:
            return player.audioOutput()
        except Exception:
            return None

    def _apply_volume_all(self):
        for pl in (getattr(self, "_cap_player", None), getattr(self, "_cap_player2", None)):
            try:
                self._apply_volume_to_audio(self._player_audio(pl))
            except Exception:
                pass
        # áudio da câmera / placa de captura
        try:
            ain = getattr(self, "_cam_audio_in", None)
            if ain is not None:
                vol = 0.0 if getattr(self, "cap_muted", False) else max(0.0, min(1.0, float(getattr(self, "cap_volume", 80)) / 100.0))
                if hasattr(ain, "setVolume"):
                    ain.setVolume(vol)
                if hasattr(ain, "setMuted"):
                    ain.setMuted(bool(getattr(self, "cap_muted", False)))
        except Exception:
            pass
        # cria audio se player existe sem saída
        for attr in ("_cap_player", "_cap_player2"):
            try:
                pl = getattr(self, attr, None)
                if pl is None or self._player_audio(pl) is not None:
                    continue
                if QAudioOutput is None:
                    continue
                audio = QAudioOutput(self)
                pl.setAudioOutput(audio)
                try:
                    pl._amp_audio = audio
                except Exception:
                    pass
                self._apply_volume_to_audio(audio)
            except Exception:
                pass

    def _tick_vu(self):
        """VU visual: volume × atividade de reprodução (leve)."""
        try:
            playing = bool(getattr(self.capture, "bg_playing", False) or getattr(self.capture, "vid2_playing", False))
            vol = 0 if getattr(self, "cap_muted", False) else int(getattr(self, "cap_volume", 80) or 0)
            if not playing or vol <= 0:
                target = 0.0
            else:
                # oscilação leve para “vida” no VU
                import math
                t = time.time()
                wobble = 0.55 + 0.45 * abs(math.sin(t * 7.0)) * (0.7 + 0.3 * abs(math.sin(t * 3.3)))
                target = vol * wobble
            cur = float(getattr(self, "_vu_level", 0.0) or 0.0)
            # ataque rápido / release médio
            if target > cur:
                cur = cur * 0.35 + target * 0.65
            else:
                cur = cur * 0.82 + target * 0.18
            self._vu_level = cur
            try:
                self.bar_cap_vu.setValue(int(max(0, min(100, round(cur)))))
            except Exception:
                pass
            try:
                self._update_timeline_progress()
            except Exception:
                pass
        except Exception:
            pass

    def _probe_video_duration_sec(self, path):
        """Duração em segundos (cache) — NUNCA bloqueia a interface.

        v1.6.2: antes sondava na hora, na thread da GUI (ffprobe
        síncrono com timeout de 4 s ou QEventLoop de até 1,2 s por
        arquivo), para TODOS os vídeos da fila ao clicar em
        "+ Vídeos" — era o travamento/demora ao carregar, ainda
        competindo com o player que abria o mesmo arquivo. Agora:
        devolve o cache (0 se ainda não sabe) e agenda a sondagem
        assíncrona, um arquivo por vez e escalonada; quando a
        duração chega, a timeline se atualiza sozinha.
        """
        if not path:
            return 0.0
        try:
            key = str(Path(path).resolve())
        except Exception:
            key = str(path)
        cache = getattr(self, "_vid_dur_cache", None)
        if not isinstance(cache, dict):
            cache = {}
            self._vid_dur_cache = cache
        if key in cache:
            try:
                return float(cache[key] or 0.0)
            except Exception:
                return 0.0
        # player já carregado com este arquivo: duração direta, sem
        # abrir um segundo decoder para o mesmo arquivo
        for pl_attr, cur in (
                ("_cap_player2", getattr(self.capture, "vid2_path", None)),
                ("_cap_player", getattr(self.capture, "bg_path", None))):
            try:
                pl = getattr(self, pl_attr, None)
                if pl is not None and cur and str(Path(cur).resolve()) == key:
                    md = int(pl.duration() or 0)
                    if md > 0:
                        cache[key] = md / 1000.0
                        return cache[key]
                    return 0.0  # carregando: a duração chega no player
            except Exception:
                pass
        self._dur_probe_schedule(key)
        return 0.0

    def _dur_probe_schedule(self, key):
        """Enfileira a sondagem assíncrona (1 por vez, escalonada)."""
        try:
            if key in self._vid_dur_cache:
                return
            if key == getattr(self, "_dur_probe_current", None):
                return
            q = getattr(self, "_dur_probe_queue", None)
            if q is None:
                q = self._dur_probe_queue = []
            if key not in q:
                q.append(key)
            if (getattr(self, "_dur_probe_current", None) is None
                    and not getattr(self, "_dur_probe_pending", False)):
                # escalona: não compete com a abertura do vídeo atual
                self._dur_probe_pending = True
                QTimer.singleShot(350, self._dur_probe_next)
        except Exception:
            pass

    def _dur_probe_next(self):
        """Sonda o próximo arquivo com um player probe assíncrono."""
        self._dur_probe_pending = False
        try:
            if getattr(self, "_dur_probe_current", None) is not None:
                return
            # Nunca sondar com vídeo carregando/tocando: um segundo
            # decoder competindo com o player principal é justamente
            # o que travava/atrasava a abertura. Espera e tenta de
            # novo — a timeline completa quando der, sem pressa.
            busy = bool(
                getattr(self, "_vid2_loading", False)
                or getattr(self, "_bg_loading", False)
                or getattr(self.capture, "vid2_playing", False)
                or getattr(self.capture, "bg_playing", False)
                or any(getattr(self.capture, "mosaic_playing", []) or []))
            if busy:
                self._dur_probe_pending = True
                QTimer.singleShot(2000, self._dur_probe_next)
                return
            q = getattr(self, "_dur_probe_queue", []) or []
            while q:
                key = q.pop(0)
                if key not in self._vid_dur_cache:
                    break
            else:
                return
            if not QT_PLAYER_OK or QMediaPlayer is None:
                self._vid_dur_cache[key] = 0.0
                return
            self._dur_probe_current = key
            probe = getattr(self, "_dur_probe_player", None)
            if probe is None:
                probe = QMediaPlayer(self)
                # sem saída de áudio/vídeo: só metadados/duração
                probe.durationChanged.connect(self._dur_probe_got)
                probe.mediaStatusChanged.connect(self._dur_probe_status)
                self._dur_probe_player = probe
            if getattr(self, "_dur_probe_timer", None) is None:
                t = QTimer(self)
                t.setSingleShot(True)
                t.timeout.connect(self._dur_probe_timeout)
                self._dur_probe_timer = t
            probe.setSource(QUrl.fromLocalFile(key))
            self._dur_probe_timer.start(2500)
        except Exception:
            self._dur_probe_finish(0.0)

    def _dur_probe_got(self, d):
        try:
            if int(d or 0) > 0:
                self._dur_probe_finish(int(d) / 1000.0)
        except Exception:
            pass

    def _dur_probe_status(self, status):
        try:
            bad = (getattr(QMediaPlayer.MediaStatus, "InvalidMedia", None),
                   getattr(QMediaPlayer.MediaStatus, "NoMedia", None))
            if status in bad:
                self._dur_probe_finish(0.0)
        except Exception:
            pass

    def _dur_probe_timeout(self):
        self._dur_probe_finish(0.0)

    def _dur_probe_finish(self, sec):
        key = getattr(self, "_dur_probe_current", None)
        if key is None:
            return  # reentrada (setSource vazio dispara NoMedia)
        self._dur_probe_current = None
        try:
            if getattr(self, "_dur_probe_timer", None) is not None:
                self._dur_probe_timer.stop()
        except Exception:
            pass
        # não limpa a fonte aqui: o próximo probe troca a mídia e
        # limpar dispara sinais reentrantes no meio do finish
        if key:
            try:
                self._vid_dur_cache[key] = float(sec or 0.0)
            except Exception:
                pass
            try:
                self._refresh_timeline_live()
            except Exception:
                pass
        if (getattr(self, "_dur_probe_queue", None)
                and not getattr(self, "_dur_probe_pending", False)):
            self._dur_probe_pending = True
            QTimer.singleShot(150, self._dur_probe_next)

    def _timeline_fmt(self, sec):
        sec = int(max(0, round(float(sec or 0))))
        h, rem = divmod(sec, 3600)
        m, s = divmod(rem, 60)
        if h > 0:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def _timeline_stats(self):
        """Retorna (total_sec, elapsed_sec, remaining_sec, n_videos, mode, playing)."""
        q = list(getattr(self.capture, "vid_queue", []) or [])
        mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
        try:
            if hasattr(self, "combo_vidq_mode") and self.combo_vidq_mode is not None:
                m = self.combo_vidq_mode.currentData()
                if m:
                    mode = str(m)
        except Exception:
            pass

        playing = False
        total = 0.0
        elapsed = 0.0

        if q:
            idx = int(getattr(self.capture, "vid_queue_index", 0) or 0)
            idx = max(0, min(len(q) - 1, idx))
            for i, pth in enumerate(q):
                d = float(self._probe_video_duration_sec(pth) or 0.0)
                if d <= 0:
                    # tenta duration do player se for o item atual
                    if i == idx:
                        try:
                            pl = getattr(self, "_cap_player2", None)
                            if pl is not None:
                                md = int(pl.duration() or 0)
                                if md > 0:
                                    d = md / 1000.0
                                    try:
                                        self._vid_dur_cache[
                                            str(Path(pth).resolve())] = d
                                    except Exception:
                                        pass
                        except Exception:
                            pass
                total += max(0.0, d)
                if i < idx:
                    elapsed += max(0.0, d)
                elif i == idx:
                    pos = 0.0
                    try:
                        pl = getattr(self, "_cap_player2", None)
                        if pl is not None:
                            pos = max(0.0, int(pl.position() or 0) / 1000.0)
                            try:
                                st = int(pl.playbackState()) if hasattr(pl, "playbackState") else int(pl.state())
                                playing_state = int(getattr(QMediaPlayer.PlaybackState, "PlayingState", 1))
                                if st == playing_state:
                                    playing = True
                            except Exception:
                                if getattr(self.capture, "vid2_playing", False):
                                    playing = True
                    except Exception:
                        pos = 0.0
                    if getattr(self.capture, "vid2_playing", False):
                        playing = True
                    elapsed += max(0.0, min(d if d > 0 else pos, pos))
        else:
            # vídeo de fundo único
            try:
                if str(getattr(self.capture, "bg_kind", "") or "") == "video":
                    pl = getattr(self, "_cap_player", None)
                    d = 0.0
                    pos = 0.0
                    if pl is not None:
                        try:
                            d = max(0.0, int(pl.duration() or 0) / 1000.0)
                            pos = max(0.0, int(pl.position() or 0) / 1000.0)
                        except Exception:
                            pass
                        try:
                            st = int(pl.playbackState()) if hasattr(pl, "playbackState") else int(pl.state())
                            playing_state = int(getattr(QMediaPlayer.PlaybackState, "PlayingState", 1))
                            if st == playing_state:
                                playing = True
                        except Exception:
                            pass
                    if d <= 0:
                        d = float(self._probe_video_duration_sec(getattr(self.capture, "bg_path", None)) or 0.0)
                    total = d
                    elapsed = min(d, pos) if d > 0 else pos
                    if getattr(self.capture, "bg_playing", False):
                        playing = True
            except Exception:
                pass

        remaining = max(0.0, total - elapsed)
        n = len(q) if q else (1 if total > 0 else 0)
        return total, elapsed, remaining, n, mode, playing

    def _update_timeline_progress(self):
        """Barra + regressivo automático do tempo restante enquanto reproduz."""
        try:
            self._refresh_timeline_live()
        except Exception:
            pass

    def _refresh_timeline_live(self):
        """Atualiza label e barra: total, decorrido e RESTANTE (contagem regressiva)."""
        lbl = getattr(self, "lbl_vidq_total", None)
        bar = getattr(self, "bar_vidq_timeline", None)
        try:
            total, elapsed, remaining, n, mode, playing = self._timeline_stats()
        except Exception:
            return

        mode_lbl = {"one": "um", "seq": "sequência", "loop": "loop fila"}.get(mode, mode)
        fmt = self._timeline_fmt

        if n <= 0 and total <= 0:
            if lbl is not None:
                try:
                    lbl.setText("Timeline · adicione vídeos na fila para somar o tempo total")
                except Exception:
                    pass
            if bar is not None:
                try:
                    bar.setValue(0)
                except Exception:
                    pass
            try:
                self.lbl_vidq_current.setText("VÍDEO ATUAL 00:00  ·  FALTAM 00:00")
            except Exception:
                pass
            return

        # Texto principal com regressivo
        if playing:
            status = "▶"
            # destaque do restante
            text = (
                f"Timeline · {status} resta {fmt(remaining)} / {fmt(total)} "
                f"· decorrido {fmt(elapsed)} · {n} vídeo(s) · {mode_lbl}"
            )
        else:
            status = "⏸" if elapsed > 0.25 else "■"
            if remaining <= 0.05 and total > 0 and elapsed >= total - 0.2:
                text = (
                    f"Timeline · fim · total {fmt(total)} · {n} vídeo(s) · {mode_lbl}"
                )
            else:
                text = (
                    f"Timeline · {status} resta {fmt(remaining)} / {fmt(total)} "
                    f"· {n} vídeo(s) · {mode_lbl}"
                )

        if lbl is not None:
            try:
                lbl.setText(text)
            except Exception:
                pass

        # Cronometragem do item atual: decorrido e regressivo individual.
        try:
            q_now = list(getattr(self.capture, "vid_queue", []) or [])
            idx_now = int(getattr(self.capture, "vid_queue_index", 0) or 0)
            cur_player = getattr(self, "_cap_player2", None) if q_now else getattr(self, "_cap_player", None)
            cur_pos = 0.0
            cur_dur = 0.0
            if cur_player is not None:
                cur_pos = max(0.0, int(cur_player.position() or 0) / 1000.0)
                cur_dur = max(0.0, int(cur_player.duration() or 0) / 1000.0)
            if q_now and 0 <= idx_now < len(q_now) and cur_dur <= 0:
                cur_dur = float(self._probe_video_duration_sec(q_now[idx_now]) or 0.0)
            elif not q_now and cur_dur <= 0:
                cur_dur = float(self._probe_video_duration_sec(getattr(self.capture, "bg_path", None)) or 0.0)
            cur_left = max(0.0, cur_dur - cur_pos) if cur_dur > 0 else 0.0
            if cur_dur > 0:
                current_text = f"VÍDEO {fmt(cur_pos)} / {fmt(cur_dur)}  ·  FALTAM {fmt(cur_left)}"
            elif n > 0:
                current_text = f"VÍDEO {max(1, idx_now + 1):02d}/{n:02d}  ·  DURAÇÃO CARREGANDO…"
            else:
                current_text = "VÍDEO ATUAL 00:00  ·  FALTAM 00:00"
            if hasattr(self, "lbl_vidq_current"):
                self.lbl_vidq_current.setText(current_text)
                self.lbl_vidq_current.setToolTip(
                    f"Vídeo atual: {fmt(cur_pos)} decorrido · {fmt(cur_left)} restante · duração {fmt(cur_dur)}"
                )
        except Exception:
            pass

        if bar is not None:
            try:
                if total <= 0:
                    bar.setValue(0)
                else:
                    # barra = progresso decorrido (enche) — regressivo visual opcional no tooltip
                    bar.setValue(int(max(0.0, min(1.0, elapsed / total)) * 1000))
                    bar.setToolTip(
                        f"Decorrido {fmt(elapsed)} · Resta {fmt(remaining)} · Total {fmt(total)}"
                    )
            except Exception:
                pass

    def _update_vidq_total_label(self):
        """Compat: atualiza timeline (total + regressivo se em play)."""
        try:
            self._refresh_timeline_live()
        except Exception:
            try:
                self.lbl_vidq_total.setText("Timeline · —")
            except Exception:
                pass


    def _apply_vid2_loop_from_mode(self, player):
        """Loop do vídeo SOBRE conforme modo da fila.
        one  -> repete o item atual (Infinite no player)
        seq  -> Once + avanço no fim
        loop -> Once + avanço e volta ao 1º
        NÃO usa _force_player_loops (esse liga handler do fundo).
        """
        if player is None:
            return False
        try:
            mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
        except Exception:
            mode = "seq"
        try:
            if hasattr(self, "combo_vidq_mode") and self.combo_vidq_mode is not None:
                m = self.combo_vidq_mode.currentData()
                if m:
                    mode = str(m)
                    self.capture.vid_queue_mode = mode
        except Exception:
            pass
        want_loop = (mode == "one")
        vals = []
        if want_loop:
            try:
                vals.append(QMediaPlayer.Loops.Infinite)
            except Exception:
                pass
            vals += [-1, 0]
        else:
            try:
                vals.append(QMediaPlayer.Loops.Once)
            except Exception:
                pass
            vals += [1]
        for val in vals:
            try:
                player.setLoops(val)
                return True
            except Exception:
                continue
        return False

    def _vidq_refresh_label(self):
        """Atualiza rótulo da fila + timeline."""
        try:
            q = list(getattr(self.capture, "vid_queue", []) or [])
        except Exception:
            q = []
        try:
            idx = int(getattr(self.capture, "vid_queue_index", 0) or 0)
        except Exception:
            idx = 0
        lbl = getattr(self, "lbl_vidq", None)
        if lbl is not None:
            try:
                if not q:
                    lbl.setText("Fila vazia")
                else:
                    idx = max(0, min(len(q) - 1, idx))
                    name = Path(q[idx]).name
                    if len(name) > 28:
                        name = name[:25] + "…"
                    if getattr(self, "_vid2_loading", False):
                        lbl.setText(f"{idx + 1}/{len(q)} · carregando… {name}")
                    else:
                        lbl.setText(f"{idx + 1}/{len(q)} · {name}")
            except Exception:
                pass
        try:
            self._refresh_timeline_live()
        except Exception:
            try:
                self._update_vidq_total_label()
            except Exception:
                pass

    def _vidq_mode_changed(self, *_):

        try:
            mode = self.combo_vidq_mode.currentData() or "seq"
        except Exception:
            mode = "seq"
        self.capture.vid_queue_mode = str(mode)
        try:
            self._apply_vid2_loop_from_mode(self._cap_player2)
        except Exception:
            pass
        try:
            names = {"one": "Um só (repete o atual)", "seq": "Sequencial", "loop": "Loop da fila"}
            self._set_pvw_status(f"Fila · modo {names.get(mode, mode)}")
        except Exception:
            pass

    def _vidq_add(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Fila de vídeos (Vídeo sobre)",
            str(Path.home()),
            "Vídeos (*.mp4 *.mkv *.mov *.webm *.avi *.m4v *.mpg *.mpeg);;Todos (*.*)",
        )
        if not paths:
            return
        video_exts = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".mpg", ".mpeg"}
        q = list(getattr(self.capture, "vid_queue", []) or [])
        for path in paths:
            try:
                path = str(Path(path).resolve())
            except Exception:
                path = str(path)
            if Path(path).suffix.lower() not in video_exts:
                continue
            if path not in q:
                q.append(path)
        if not q:
            return
        self.capture.vid_queue = q
        # sempre garante o item atual carregado (evita fila cheia e player vazio/travado)
        try:
            idx = int(getattr(self.capture, "vid_queue_index", 0) or 0)
        except Exception:
            idx = 0
        if idx >= len(q):
            idx = 0
        self.capture.vid_queue_index = idx
        # se não há player ou path diferente do item da fila, recarrega
        cur = getattr(self.capture, "vid2_path", None)
        need = (not cur) or (cur not in q) or (self._cap_player2 is None)
        if need:
            self._vidq_load_index(idx, autoplay=False)
        # v1.6.2: feedback imediato; durações são sondadas de forma
        # assíncrona/escalonada (timeline completa sozinha) — nada de
        # bloquear a interface sondando a fila inteira no clique.
        self._vidq_refresh_label()
        if need:
            self._set_pvw_status(
                f"Fila · {len(q)} vídeo(s) · carregando "
                f"{Path(q[idx]).name}…")
        else:
            self._set_pvw_status(f"Fila · {len(q)} vídeo(s) — ▶ para iniciar")

    def _vidq_load_index(self, index, autoplay=False):
        q = list(getattr(self.capture, "vid_queue", []) or [])
        if not q:
            return
        index = max(0, min(len(q) - 1, int(index)))
        self.capture.vid_queue_index = index
        path = q[index]
        try:
            self._stop_cap_media2(destroy=False)
        except Exception:
            pass
        self._pending_video2_path = path
        self.capture.vid2_path = path
        self.capture.show_image2 = True
        self.capture.vid2_playing = False
        # v1.6.2: feedback imediato enquanto o 1º frame não chega
        self._vid2_loading = True
        self._vid2_want_play = bool(autoplay)
        self._vid2_heavy_warned = False
        self._vidq_refresh_label()
        self._set_pvw_status(
            f"Fila {index+1}/{len(q)} · carregando {Path(path).name}…")
        QTimer.singleShot(10, lambda: self._load_cap_video2_deferred_play(autoplay))

    def _load_cap_video2_deferred_play(self, autoplay=False):
        self._load_cap_video2_deferred()
        try:
            if self._cap_player2 is not None:
                # NÃO usar loop do fundo — regras da fila
                self._apply_vid2_loop_from_mode(self._cap_player2)
                try:
                    self._cap_player2.mediaStatusChanged.disconnect(self._on_vid2_status)
                except Exception:
                    pass
                try:
                    self._cap_player2.mediaStatusChanged.connect(self._on_vid2_status)
                except Exception:
                    pass
                try:
                    if getattr(self, "_vid2_end_timer", None) is None:
                        self._vid2_end_timer = QTimer(self)
                        self._vid2_end_timer.setInterval(250)
                        self._vid2_end_timer.timeout.connect(self._vid2_end_poll)
                    self._vid2_end_timer.start()
                except Exception:
                    pass
                # v1.6.2: play para decodificar já; quem pausa (se não
                # for autoplay) é a chegada do 1º frame no motor —
                # antes pausava aos 40 ms, muitas vezes ANTES do frame
                # chegar: tela preta/"travado" e demora percebida.
                # Sem setPosition(0): a mídia nova já nasce no início
                # (seek extra só atrasa o primeiro frame).
                self._vid2_loading = True
                self._vid2_want_play = bool(autoplay)
                try:
                    self._cap_player2.play()
                    if autoplay:
                        self.capture.vid2_playing = True
                except Exception:
                    pass
                QTimer.singleShot(4000, self._vid2_loading_timeout)
        except Exception as e:
            print("[vidq load]", e)
        finally:
            try:
                self._vid2_busy = False
            except Exception:
                pass
        self._vidq_refresh_label()

    def _vid2_loading_timeout(self):
        """1º frame não chegou em 4 s: avisa sem travar o programa."""
        try:
            if not getattr(self, "_vid2_loading", False):
                return
            self._vid2_loading = False
            self._vid2_want_play = False
            if not getattr(self.capture, "vid2_playing", False):
                try:
                    if self._cap_player2 is not None:
                        self._cap_player2.pause()
                except Exception:
                    pass
            self._vidq_refresh_label()
            self._set_pvw_status(
                "Vídeo demorou para abrir — tente ▶ ou outro arquivo "
                "(MP4 H.264 abre mais rápido)")
        except Exception:
            pass

    def _vid2_pause_after_first_frame(self):
        """Após kick de decode, pausa no 1º frame (não deixa preto/travado)."""
        try:
            if getattr(self.capture, "vid2_playing", False):
                return  # usuário já deu play
            pl = getattr(self, "_cap_player2", None)
            if pl is None:
                return
            pl.pause()
            try:
                if int(pl.position() or 0) > 200:
                    pl.setPosition(0)
                    pl.pause()
            except Exception:
                pass
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception:
            pass

    def _on_vid2_status(self, status):
        end = getattr(QMediaPlayer.MediaStatus, "EndOfMedia", None)
        if status != end:
            return
        self._vidq_advance_after_end()

    def _vid2_end_poll(self):
        """Fallback se mediaStatus EndOfMedia não disparar + timeline ao vivo."""
        try:
            try:
                self._refresh_timeline_live()
            except Exception:
                pass
            if not getattr(self.capture, "vid2_playing", False):
                return
            pl = getattr(self, "_cap_player2", None)
            if pl is None:
                return
            mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
            if mode == "one":
                return  # loop infinito no item
            try:
                dur = int(pl.duration() or 0)
                pos = int(pl.position() or 0)
            except Exception:
                return
            if dur > 500 and pos >= max(0, dur - 120):
                # evita retrigger
                if getattr(self, "_vid2_end_guard", False):
                    return
                self._vid2_end_guard = True
                try:
                    pl.pause()
                except Exception:
                    pass
                self._vidq_advance_after_end()
                QTimer.singleShot(400, lambda: setattr(self, "_vid2_end_guard", False))
        except Exception:
            pass

    def _vidq_advance_after_end(self):
        """Chamado no fim de um item: one=recomeça; seq=próximo/para; loop=próximo/volta."""
        if getattr(self, "_vid2_advancing", False):
            return
        self._vid2_advancing = True
        try:
            mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
            try:
                if hasattr(self, "combo_vidq_mode") and self.combo_vidq_mode is not None:
                    m = self.combo_vidq_mode.currentData()
                    if m:
                        mode = str(m)
                        self.capture.vid_queue_mode = mode
            except Exception:
                pass
            q = list(getattr(self.capture, "vid_queue", []) or [])
            pl = getattr(self, "_cap_player2", None)

            if mode == "one" or (len(q) <= 1 and mode != "seq"):
                # modo "Um só": sempre recomeça o item
                if mode == "one" and pl is not None:
                    try:
                        pl.setPosition(0)
                        pl.play()
                        self.capture.vid2_playing = True
                        self._set_pvw_status("Vídeo sobre · loop item")
                    except Exception:
                        pass
                    return
                # um único item em seq: respeita Loop vídeo do fundo; senão para
                if self._loop_enabled() and pl is not None:
                    try:
                        pl.setPosition(0)
                        pl.play()
                        self.capture.vid2_playing = True
                    except Exception:
                        pass
                else:
                    try:
                        self.capture.vid2_playing = False
                        if pl is not None:
                            pl.pause()
                    except Exception:
                        pass
                    try:
                        self._set_pvw_status("Vídeo sobre · fim")
                    except Exception:
                        pass
                return

            i = int(getattr(self.capture, "vid_queue_index", 0) or 0)
            nxt = i + 1
            if nxt >= len(q):
                if mode == "loop":
                    nxt = 0
                else:
                    # sequencial: fim da lista
                    try:
                        self.capture.vid2_playing = False
                        if pl is not None:
                            pl.pause()
                    except Exception:
                        pass
                    self._set_pvw_status("Fila · fim da sequência")
                    self._vidq_refresh_label()
                    return
            self._vidq_load_index(nxt, autoplay=True)
        finally:
            QTimer.singleShot(300, lambda: setattr(self, "_vid2_advancing", False))

    def _vidq_step(self, delta):
        q = list(getattr(self.capture, "vid_queue", []) or [])
        if not q:
            return
        i = int(getattr(self.capture, "vid_queue_index", 0) or 0) + int(delta)
        mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
        if mode == "loop":
            i = i % len(q)
        else:
            i = max(0, min(len(q) - 1, i))
        playing = bool(getattr(self.capture, "vid2_playing", False))
        self._vidq_load_index(i, autoplay=playing)

    def _vidq_play(self):
        """Play do vídeo sobre / fila — carrega se preciso e inicia."""
        q = list(getattr(self.capture, "vid_queue", []) or [])
        # se fila vazia mas há path avulso, usa como item único
        if not q:
            p = getattr(self.capture, "vid2_path", None)
            if p:
                q = [str(p)]
                self.capture.vid_queue = q
                self.capture.vid_queue_index = 0
            else:
                try:
                    self._set_pvw_status("Fila vazia — use ＋ Vídeos para adicionar")
                except Exception:
                    pass
                return
        # precisa carregar player?
        need_load = (
            self._cap_player2 is None
            or not getattr(self.capture, "vid2_path", None)
            or str(getattr(self.capture, "vid2_path", "")) not in [str(x) for x in q]
        )
        if need_load:
            idx = int(getattr(self.capture, "vid_queue_index", 0) or 0)
            self._vidq_load_index(idx, autoplay=True)
            return
        self._vid2_want_play = True
        try:
            self._apply_vid2_loop_from_mode(self._cap_player2)
        except Exception as e:
            print("[vidq loop]", e)
        try:
            # garante timer de fim / status
            try:
                self._cap_player2.mediaStatusChanged.disconnect(self._on_vid2_status)
            except Exception:
                pass
            try:
                self._cap_player2.mediaStatusChanged.connect(self._on_vid2_status)
            except Exception:
                pass
            try:
                if getattr(self, "_vid2_end_timer", None) is None:
                    self._vid2_end_timer = QTimer(self)
                    self._vid2_end_timer.setInterval(250)
                    self._vid2_end_timer.timeout.connect(self._vid2_end_poll)
                self._vid2_end_timer.start()
            except Exception:
                pass
            self._cap_player2.play()
            self.capture.vid2_playing = True
            self.capture.show_image2 = True
            mode = str(getattr(self.capture, "vid_queue_mode", "seq") or "seq")
            self._set_pvw_status(f"Vídeo sobre · play ({mode})")
            try:
                self._vidq_refresh_label()
            except Exception:
                pass
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception as e:
            print("[vidq play]", e)
            try:
                self._set_pvw_status(f"Play falhou · {e}")
            except Exception:
                pass

    def _vidq_pause(self):
        try:
            if self._cap_player2 is not None:
                self._cap_player2.pause()
                self.capture.vid2_playing = False
                self._set_pvw_status("Vídeo sobre · pause")
            try:
                t = getattr(self, "_vid2_end_timer", None)
                if t is not None:
                    t.stop()
            except Exception:
                pass
        except Exception:
            pass

    def _vidq_stop(self):
        try:
            if self._cap_player2 is not None:
                self._cap_player2.pause()
                self._cap_player2.setPosition(0)
                self.capture.vid2_playing = False
                self._set_pvw_status("Vídeo sobre · stop")
            try:
                t = getattr(self, "_vid2_end_timer", None)
                if t is not None:
                    t.stop()
            except Exception:
                pass
        except Exception:
            pass

    def _vidq_clear(self):
        self.capture.vid_queue = []
        self.capture.vid_queue_index = 0
        try:
            self._stop_cap_media2(destroy=True)
        except Exception:
            pass
        self.capture.image2 = None
        self.capture.video_frame2 = None
        self.capture.vid2_path = None
        self._vidq_refresh_label()
        self._set_pvw_status("Fila limpa")
        try:
            self.preview_capture.update()
        except Exception:
            pass

    def capture_load_media2(self):
        """Vídeo/imagem POR CIMA do fundo — mesma composição 1920×1080."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Vídeo sobre o fundo",
            str(Path.home()),
            "Vídeos (*.mp4 *.mkv *.mov *.webm *.avi *.m4v);;"
            "Imagens (*.png *.jpg *.jpeg *.bmp *.webp);;"
            "Mídia (*.mp4 *.mkv *.mov *.webm *.avi *.m4v *.png *.jpg *.jpeg *.bmp *.webp);;"
            "Todos (*.*)",
        )
        if not path:
            return
        try:
            path = str(Path(path).resolve())
        except Exception:
            path = str(path)
        ext = Path(path).suffix.lower()
        video_exts = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".mpg", ".mpeg"}
        try:
            self._stop_cap_media2(destroy=False)
        except Exception:
            pass
        if ext in video_exts:
            if not QT_PLAYER_OK or QMediaPlayer is None:
                try:
                    QMessageBox.warning(self, "Mídia 2", "Player de vídeo indisponível.")
                except Exception:
                    pass
                return
            self._pending_video2_path = path
            self.capture.vid2_path = path
            self.capture.show_image2 = True
            self.capture.vid2_playing = False
            self._vid2_loading = True
            self._vid2_want_play = False
            self._vid2_heavy_warned = False
            # se a fila estiver vazia, este arquivo vira item único
            try:
                q = list(getattr(self.capture, "vid_queue", []) or [])
                if path not in q:
                    # não apaga fila existente se usuário só trocou um overlay avulso
                    if not q:
                        self.capture.vid_queue = [path]
                        self.capture.vid_queue_index = 0
                else:
                    self.capture.vid_queue_index = q.index(path)
                self._vidq_refresh_label()
            except Exception:
                pass
            self._set_pvw_status(f"Carregando vídeo sobre fundo… {Path(path).name}")
            QTimer.singleShot(10, lambda: self._load_cap_video2_deferred_play(False))
            return
        pix = QPixmap(path)
        if pix.isNull():
            try:
                QMessageBox.warning(self, "Mídia 2", "Não foi possível carregar.")
            except Exception:
                pass
            return
        if pix.width() > 1280:
            pix = pix.scaledToWidth(1280, Qt.SmoothTransformation)
        self.capture.image2 = self._limit_pixmap(pix, 1920) if hasattr(self, "_limit_pixmap") else pix
        self.capture.video_frame2 = None
        self.capture.show_image2 = True
        self.capture.vid2_path = path
        # mantém escala/posição se já havia camada sobre ajustada
        self._set_pvw_status(f"Imagem sobre fundo · {Path(path).name}")
        try:
            self.preview_capture.update()
        except Exception:
            pass

    def _load_cap_video2_deferred(self):
        path = getattr(self, "_pending_video2_path", None)
        if not path:
            return
        self._pending_video2_path = None
        self._vid2_busy = True
        self._last_vid2_frame_t = 0.0
        try:
            reused = False
            if self._cap_player2 is not None and self._cap_vsink2 is not None:
                try:
                    try:
                        self._cap_vsink2.videoFrameChanged.disconnect(self._on_bg_video2_frame)
                    except Exception:
                        pass
                    try:
                        self._cap_player2.pause()
                    except Exception:
                        pass
                    # stop() em alguns backends trava a UI — setSource já troca a mídia
                    try:
                        self._cap_player2.setSource(QUrl.fromLocalFile(path))
                    except Exception:
                        try:
                            self._cap_player2.stop()
                            self._cap_player2.setSource(QUrl.fromLocalFile(path))
                        except Exception:
                            raise
                    try:
                        self._apply_vid2_loop_from_mode(self._cap_player2)
                    except Exception:
                        pass
                    try:
                        self._cap_player2.setPlaybackRate(1.0)
                    except Exception:
                        pass
                    try:
                        self._cap_vsink2.videoFrameChanged.connect(
                            self._on_bg_video2_frame, Qt.ConnectionType.DirectConnection
                        )
                    except Exception:
                        self._cap_vsink2.videoFrameChanged.connect(self._on_bg_video2_frame)
                    reused = True
                except Exception:
                    reused = False
                    try:
                        self._stop_cap_media2(destroy=True)
                    except Exception:
                        pass
            if not reused:
                player, sink = self._safe_make_player(path, self._on_bg_video2_frame, None)
                self._cap_player2 = player
                self._cap_vsink2 = sink
                self._cap_audio2 = None
            try:
                self._apply_vid2_loop_from_mode(self._cap_player2)
            except Exception:
                pass
            try:
                self._cap_player2.mediaStatusChanged.disconnect(self._on_vid2_status)
            except Exception:
                pass
            try:
                self._cap_player2.mediaStatusChanged.connect(self._on_vid2_status)
            except Exception:
                pass
            self.capture.vid2_path = path
            self.capture.show_image2 = True
            self.capture.vid2_playing = False
            self._set_pvw_status(
                f"Carregando vídeo sobre fundo… {Path(path).name}")
            try:
                # atualiza duração quando metadata chegar
                QTimer.singleShot(400, self._update_vidq_total_label)
                QTimer.singleShot(1200, self._update_vidq_total_label)
            except Exception:
                pass
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception as e:
            self._vid2_loading = False
            try:
                self._stop_cap_media2(destroy=True)
            except Exception:
                pass
            try:
                QMessageBox.warning(self, "Vídeo sobre", "Falha ao abrir:\n" + str(e))
            except Exception:
                pass
        finally:
            self._vid2_busy = False

    def _cap_video_soft_recover(self):
        """Erro do decoder: pausa / isola — nunca fecha o app."""
        try:
            self.capture.bg_playing = False
            if self._cap_player is not None:
                try:
                    self._cap_player.pause()
                except Exception:
                    pass
            self._set_pvw_status("Vídeo com erro — pausado (app continua)")
        except Exception:
            pass

    def _list_active_capture_elements(self):
        """Elementos atualmente presentes na cena de captura (id, rótulo)."""
        items = []
        st = getattr(self, "capture", None)
        if st is None:
            return items
        try:
            if getattr(st, "camera_on", False):
                items.append(("camera", "Câmera / captura HDMI-USB"))
        except Exception:
            pass
        try:
            kind = getattr(st, "bg_kind", "") or ""
            if kind == "video" and getattr(st, "bg_path", None):
                name = Path(str(st.bg_path)).name
                items.append(("bg_video", f"Vídeo de fundo · {name}"))
            elif kind == "image" and getattr(st, "image", None) is not None:
                items.append(("bg_image", "Imagem de fundo"))
            elif kind == "slideshow" and list(getattr(st, "slide_paths", []) or []):
                n = len(st.slide_paths)
                items.append(("slideshow", f"Slideshow · {n} foto(s)"))
            elif kind == "gif" and getattr(st, "bg_path", None):
                name = Path(str(st.bg_path)).name
                items.append(("gif", f"GIF de fundo · {name}"))
            elif getattr(st, "image", None) is not None and kind not in ("video", "slideshow"):
                items.append(("bg_image", "Imagem de fundo"))
        except Exception:
            pass
        try:
            if getattr(st, "image2", None) is not None or getattr(st, "vid2_path", None):
                p2 = getattr(st, "vid2_path", None)
                label = f"Mídia sobre (vídeo 2) · {Path(str(p2)).name}" if p2 else "Mídia sobre (imagem/vídeo 2)"
                items.append(("media2", label))
        except Exception:
            pass
        try:
            q = list(getattr(st, "vid_queue", []) or [])
            if q:
                items.append(("vid_queue", f"Fila de vídeos · {len(q)} item(ns)"))
        except Exception:
            pass
        try:
            col = getattr(st, "bg_color", None)
            if col is not None and QColor(col).name().lower() not in ("#000000", "#000"):
                items.append(("bg_color", f"Cor de fundo · {QColor(col).name()}"))
        except Exception:
            pass
        try:
            if getattr(st, "overlay_crono", False):
                items.append(("overlay_crono", "Overlay · Cronômetro"))
            if getattr(st, "overlay_clock", False):
                items.append(("overlay_clock", "Overlay · Relógio"))
        except Exception:
            pass
        try:
            if getattr(self, "footer_cap_active", False) and (getattr(self, "footer_cap_text", "") or "").strip():
                items.append(("footer_cap", "Texto da captura (rodapé)"))
        except Exception:
            pass
        return items

    def _clear_capture_element(self, key):
        """Remove um elemento da captura pelo id."""
        st = self.capture
        if key == "camera":
            self.capture_stop_camera()
            self._set_pvw_status("Câmera desligada")
        elif key in ("bg_video", "bg_image", "gif", "slideshow"):
            self.capture_clear_image()
        elif key == "media2":
            try:
                self._stop_cap_media2()
            except Exception:
                pass
            st.image2 = None
            st.vid2_path = None
            st.show_image2 = False
            self._set_pvw_status("Mídia sobre removida")
        elif key == "vid_queue":
            try:
                self._vidq_clear()
            except Exception:
                st.vid_queue = []
                st.vid_queue_index = 0
            self._set_pvw_status("Fila de vídeos limpa")
        elif key == "bg_color":
            st.bg_color = QColor("#000000")
            try:
                self.btn_cap_bg.setStyleSheet(
                    "background:#000; color:#fff; font-weight:700; padding:4px 8px;"
                )
            except Exception:
                pass
            self._set_pvw_status("Cor de fundo → preto")
        elif key == "overlay_crono":
            st.overlay_crono = False
            try:
                self.chk_cap_overlay_crono.blockSignals(True)
                self.chk_cap_overlay_crono.setChecked(False)
                self.chk_cap_overlay_crono.blockSignals(False)
            except Exception:
                pass
            self._set_pvw_status("Overlay cronômetro oculto")
        elif key == "overlay_clock":
            st.overlay_clock = False
            try:
                self.chk_cap_overlay_clock.blockSignals(True)
                self.chk_cap_overlay_clock.setChecked(False)
                self.chk_cap_overlay_clock.blockSignals(False)
            except Exception:
                pass
            self._set_pvw_status("Overlay relógio oculto")
        elif key == "footer_cap":
            self.footer_cap_active = False
            try:
                self.chk_footer_cap.blockSignals(True)
                self.chk_footer_cap.setChecked(False)
                self.chk_footer_cap.blockSignals(False)
            except Exception:
                pass
            self._set_pvw_status("Texto da captura oculto")
        try:
            self._cap_composite_t = 0.0
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def capture_clear_menu(self):
        """Diálogo: lista elementos ativos e permite apagar um ou todos."""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QDialogButtonBox, QLabel

        items = self._list_active_capture_elements()
        dlg = QDialog(self)
        dlg.setWindowTitle("Limpar elementos da captura")
        dlg.resize(420, 360)
        lay = QVBoxLayout(dlg)
        if not items:
            lay.addWidget(QLabel("Nenhum elemento ativo na captura no momento."))
            bb = QDialogButtonBox(QDialogButtonBox.Close)
            bb.rejected.connect(dlg.reject)
            bb.accepted.connect(dlg.accept)
            lay.addWidget(bb)
            dlg.exec()
            return

        lay.addWidget(QLabel(
            "Marque o que deseja remover da janela de captura\n"
            "(pode escolher um, vários ou todos):"
        ))
        lst = QListWidget()
        lst.setSelectionMode(QListWidget.NoSelection)
        for key, label in items:
            it = QListWidgetItem(label)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked)
            it.setData(Qt.UserRole, key)
            lst.addItem(it)
        lay.addWidget(lst, 1)

        row = QHBoxLayout()
        btn_all = QPushButton("Marcar todos")
        btn_none = QPushButton("Desmarcar")
        btn_all.clicked.connect(lambda: [lst.item(i).setCheckState(Qt.Checked) for i in range(lst.count())])
        btn_none.clicked.connect(lambda: [lst.item(i).setCheckState(Qt.Unchecked) for i in range(lst.count())])
        row.addWidget(btn_all)
        row.addWidget(btn_none)
        row.addStretch(1)
        lay.addLayout(row)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Apagar selecionados")
        bb.accepted.connect(dlg.accept)
        bb.rejected.connect(dlg.reject)
        lay.addWidget(bb)

        if dlg.exec() != QDialog.Accepted:
            return

        keys = []
        for i in range(lst.count()):
            it = lst.item(i)
            if it.checkState() == Qt.Checked:
                keys.append(it.data(Qt.UserRole))
        if not keys:
            return
        # ordem segura: mídias antes de overlays
        order = ["camera", "bg_video", "bg_image", "gif", "slideshow", "media2",
                 "vid_queue", "bg_color", "footer_cap", "overlay_crono", "overlay_clock"]
        keys_sorted = [k for k in order if k in keys] + [k for k in keys if k not in order]
        for k in keys_sorted:
            try:
                self._clear_capture_element(k)
            except Exception as e:
                print("[clear element]", k, e)
        self._set_pvw_status(f"Removidos: {len(keys_sorted)} elemento(s)")
        try:
            self._cap_composite_t = 0.0
            self.preview_capture.update()
        except Exception:
            pass

    def capture_clear_image(self):
        try:
            self._slide_timer.stop()
        except Exception:
            pass
        try:
            self._slide_fade_timer.stop()
        except Exception:
            pass
        self.capture.slide_paths = []
        self.capture.slide_index = 0
        self.capture.slide_running = False
        self.capture.slide_fading = False
        self.capture.slide_prev = None
        self.capture.slide_frame = None
        self.capture.slide_cache = {}
        try:
            self.btn_slide_play.blockSignals(True)
            self.btn_slide_play.setChecked(False)
            self.btn_slide_play.setText("▶ slides")
            self.btn_slide_play.blockSignals(False)
        except Exception:
            pass
        self._stop_cap_bg_media()
        self.capture.image = None
        self._set_pvw_status("Imagem/vídeo removido")
        try:
            self.preview_capture.update()
        except Exception:
            pass

    def capture_pick_bg(self):
        """Fundo: cor sólida OU imagem de fundo."""
        from PySide6.QtWidgets import QMenu
        menu = QMenu(self)
        act_col = menu.addAction("Cor de fundo…")
        act_img = menu.addAction("Imagem de fundo…")
        chosen = menu.exec(self.btn_cap_bg.mapToGlobal(self.btn_cap_bg.rect().bottomLeft()))
        if chosen == act_col:
            c = QColorDialog.getColor(self.capture.bg_color, self, "Cor de fundo da captura")
            if c.isValid():
                self.capture.bg_color = c
                self.btn_cap_bg.setStyleSheet(
                    f"background:{c.name()}; color:#fff; font-weight:700; padding:4px 8px;"
                )
                try:
                    self.preview_capture.update()
                except Exception:
                    pass
        elif chosen == act_img:
            path, _ = QFileDialog.getOpenFileName(
                self, "Imagem de fundo",
                str(Path.home()),
                "Imagens (*.png *.jpg *.jpeg *.bmp *.webp);;Todos (*.*)",
            )
            if not path:
                return
            pix = QPixmap(path)
            if pix.isNull():
                QMessageBox.warning(self, "Fundo", "Não foi possível carregar.")
                return
            kind = str(getattr(self.capture, "bg_kind", "") or "")
            if kind in ("video", "gif"):
                self._stop_cap_bg_media()
            self.capture.image = pix
            self.capture.show_image = True
            if kind != "slideshow":
                self.capture.bg_kind = "image"
                self.capture.bg_path = path
            self._set_pvw_status(f"Fundo imagem · {Path(path).name}")
            try:
                self.preview_capture.update()
            except Exception:
                pass

    def _on_cap_fill_changed(self, *_):
        """Modo de encaixe no telão da captura: fill / fit / stretch."""
        try:
            self.cap_fill_mode = self.combo_cap_fill.currentData() or "fill"
        except Exception:
            self.cap_fill_mode = "fill"
        try:
            self.preview_capture.update()
        except Exception:
            pass
        try:
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass
        try:
            mode = str(getattr(self, "cap_fill_mode", "fill") or "fill")
            labels = {"fill": "Preencher (sem cortar)", "fit": "Fit 16:9", "stretch": "Esticar"}
            self._set_pvw_status(f"Captura · {labels.get(mode, mode)}")
        except Exception:
            pass

    def _cap_overlay_flags(self, *_):
        try:
            self.capture.overlay_crono = self.chk_cap_overlay_crono.isChecked()
            self.capture.overlay_clock = self.chk_cap_overlay_clock.isChecked()
        except Exception:
            pass
        try:
            self.preview_capture.update()
        except Exception:
            pass
        try:
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _cap_zoom(self, direction):
        s = float(getattr(self.capture, "media_scale", 0.42) or 0.42)
        s = max(0.08, min(1.5, s + (0.06 if direction > 0 else -0.06)))
        self.capture.media_scale = s
        try:
            self.slider_cam_size.blockSignals(True)
            self.slider_cam_size.setValue(int(round(s * 100)))
            self.slider_cam_size.blockSignals(False)
            self.lbl_cam_size.setText(f"{int(s * 100)}%")
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _on_cam_size_slider(self, v):
        s = max(0.06, min(3.0, int(v) / 100.0))
        self.capture.media_scale = s
        try:
            shape = str(getattr(self.capture, "cam_shape", "full") or "full")
            fr = getattr(self.capture, "camera_frame", None)
            frame_ar = (fr.width() / float(max(1, fr.height()))) if fr is not None and not fr.isNull() else (16 / 9)
            nx, ny = self.capture.media_pos
            self.capture.media_pos = clamp_camera_norm(nx, ny, s, shape, frame_ar)
        except Exception:
            pass
        try:
            self.lbl_cam_size.setText(f"{int(s * 100)}%")
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _cam_preset_pip(self):
        """Câmera pequena no canto — deixa imagem/vídeo de fundo bem visível."""
        self.capture.media_scale = 0.32
        self.capture.media_pos = (0.82, 0.78)
        try:
            self.slider_cam_size.blockSignals(True)
            self.slider_cam_size.setValue(32)
            self.slider_cam_size.blockSignals(False)
            self.lbl_cam_size.setText("32%")
        except Exception:
            pass
        self._set_pvw_status("PiP · câmera 32% canto")
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass

    def _cap_reset_media(self):
        self.capture.media_scale = 0.42
        self.capture.media_pos = (0.78, 0.72)
        self.capture.bg_scale = 1.0
        self.capture.bg_pos = (0.50, 0.50)
        try:
            self.slider_cam_size.blockSignals(True)
            self.slider_cam_size.setValue(42)
            self.slider_cam_size.blockSignals(False)
            self.lbl_cam_size.setText("42%")
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass


    def _toggle_cap_play(self, checked):
        """Play/pause do cronômetro da captura — independente do principal."""
        checked = bool(checked)
        try:
            if hasattr(self, "chk_cap_overlay_crono") and self.chk_cap_overlay_crono is not None:
                if not self.chk_cap_overlay_crono.isChecked():
                    self.chk_cap_overlay_crono.setChecked(True)
                    self.capture.overlay_crono = True
        except Exception:
            pass
        self.running_cap = checked
        if checked:
            self.expired_cap_active = False
            self.overtime_running_cap = False
            self.overtime_seconds_cap = 0.0
            self._cap_text_edit_busy = False  # garante repaint do tick
        try:
            self.btn_cap_play.blockSignals(True)
            self.btn_cap_play.setChecked(checked)
            self.btn_cap_play.setText("⏸" if checked else "▶")
            self.btn_cap_play.blockSignals(False)
        except Exception:
            pass
        try:
            sec = int(getattr(self, "total_seconds_cap", 0) or 0)
            mode = "regressivo" if self.count_down_cap else "progressivo"
            if checked:
                self._set_pvw_status(f"Crono captura ▶ {mode} · {sec}s")
            else:
                self._set_pvw_status(f"Crono captura ⏸ · {sec}s")
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _cap_regressivo(self, checked):
        self.count_down_cap = bool(checked)
        try:
            self._set_pvw_status(
                "Crono captura · regressivo ON" if checked else "Crono captura · progressivo"
            )
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _on_cap_expired_option(self, checked):
        self.auto_expired_cap = bool(checked)
        if not checked:
            self.expired_cap_active = False
            self.overtime_running_cap = False
            self.overtime_seconds_cap = 0.0
            try:
                self.preview_capture.update()
            except Exception:
                pass

    def _apply_cap_time(self):
        try:
            m = int(self.spin_cap_min.value()) if hasattr(self, "spin_cap_min") else 0
            s = int(self.spin_cap_sec.value()) if hasattr(self, "spin_cap_sec") else 0
        except Exception:
            m, s = 0, 0
        self.total_seconds_cap = max(0, min(359999, m * 60 + s))
        self.expired_cap_active = False
        self.overtime_running_cap = False
        self.overtime_seconds_cap = 0.0
        try:
            self.capture.overlay_crono = True
            if hasattr(self, "chk_cap_overlay_crono"):
                self.chk_cap_overlay_crono.blockSignals(True)
                self.chk_cap_overlay_crono.setChecked(True)
                self.chk_cap_overlay_crono.blockSignals(False)
        except Exception:
            pass
        try:
            self._set_pvw_status(f"Crono captura · tempo {m:02d}:{s:02d}")
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception:
            pass

    def _reset_cap_timer(self):
        self.running_cap = False
        self.total_seconds_cap = 0
        self.expired_cap_active = False
        self.overtime_running_cap = False
        self.overtime_seconds_cap = 0.0
        try:
            self.btn_cap_play.blockSignals(True)
            self.btn_cap_play.setChecked(False)
            self.btn_cap_play.setText("▶")
            self.btn_cap_play.blockSignals(False)
        except Exception:
            pass
        try:
            if hasattr(self, "spin_cap_min") and self.spin_cap_min is not None:
                self.spin_cap_min.blockSignals(True)
                self.spin_cap_sec.blockSignals(True)
                self.spin_cap_min.setValue(0)
                self.spin_cap_sec.setValue(0)
                self.spin_cap_min.blockSignals(False)
                self.spin_cap_sec.blockSignals(False)
        except Exception:
            pass
        try:
            self.atualizar_texto_cronometro_cap()
        except Exception:
            pass
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass
        try:
            self._update_vidq_total_label()
        except Exception:
            pass

    def _effective_crono_color_cap(self):
        """Cor do regressivo na captura: amarelo ≤20 min, vermelho ≤10 min."""
        base = getattr(self, "_user_color_crono_cap", None) or getattr(self, "color_crono_cap", "#00FFCC")
        if not getattr(self, "count_down_cap", False):
            return base
        sec = max(0, int(getattr(self, "total_seconds_cap", 0)))
        if sec <= 600:
            return "#FF2222"
        if sec <= 1200:
            return "#FFD600"
        return base

    def atualizar_texto_cronometro_cap(self):
        """Atualiza dígitos MM:SS do cronômetro da captura."""
        sec = max(0, int(getattr(self, "total_seconds_cap", 0) or 0))
        mm = (sec // 60) % 100
        ss = sec % 60
        try:
            self.dig_cap_min_dez.setText(str(mm // 10))
            self.dig_cap_min_uni.setText(str(mm % 10))
            self.dig_cap_seg_dez.setText(str(ss // 10))
            self.dig_cap_seg_uni.setText(str(ss % 10))
        except Exception:
            pass

    def _style_cap_color_btn(self, btn, hx):
        """Relevo 3D + cor escolhida (Crono / Relógio)."""
        btn.setStyleSheet(
            f"QPushButton{{"
            f"  background: qlineargradient(x1:0,y1:0,x2:0,y2:1,"
            f"    stop:0 {hx}, stop:1 #1A2430);"
            f"  color:#0A1018; font-size:12px; font-weight:900;"
            f"  border:1px solid #9AAABC; border-top:1px solid #E0F0FF;"
            f"  border-bottom:2px solid #060A10; border-radius:7px; padding:2px 10px;"
            f"}}"
            f"QPushButton:hover{{border-top:1px solid #FFFFFF;}}"
        )

    def _pick_color_cap(self, which):
        initial = self.color_crono_cap if which == "crono" else self.color_clock_cap
        col = QColorDialog.getColor(QColor(initial), self, "Cor do overlay (captura)")
        if not col.isValid():
            return
        hx = col.name()
        if which == "crono":
            self.color_crono_cap = hx
            self._user_color_crono_cap = hx
            self._style_cap_color_btn(self.btn_color_crono_cap, hx)
        else:
            self.color_clock_cap = hx
            self._style_cap_color_btn(self.btn_color_clock_cap, hx)
        try:
            self.preview_capture.update()
            for w in self.capture_outputs.values():
                w.update()
        except Exception:
            pass


    def project_capture(self):
        self._set_screen_off_state("cap", False)
        try:
            # usa o modo do combo (padrão: Preencher tela — sem faixas)
            if hasattr(self, "combo_cap_fill"):
                self.cap_fill_mode = self.combo_cap_fill.currentData() or "fill"
            else:
                self.cap_fill_mode = "fill"
        except Exception:
            self.cap_fill_mode = "fill"
        try:
            self._refill_cap_monitors()
        except Exception:
            pass
        try:
            idxs = self._monitor_indices(self.combo_cap_mon)
        except Exception:
            idxs = [0]
        if not idxs:
            idxs = [0]
        self.close_capture_outputs()
        opened = []
        for i in idxs:
            try:
                w = CaptureOutput(self)
                # respeita o blackout da captura se ele estiver acionado
                # (religar a tela não desfaz o blackout sem o operador pedir)
                w.set_blackout(bool(getattr(self, "_cap_blackout", False)))
                # garante paint ativo
                try:
                    w._timer.start()
                except Exception:
                    pass
                w.show_on_screen(i, fullscreen=True)
                w.update()
                self.capture_outputs[f"cap_{i}"] = w
                try:
                    self._gpu_apply_mode()
                except Exception:
                    pass
                opened.append(i)
            except Exception as e:
                print("[project_capture]", i, e)
        if opened:
            self._keep_panel_operable()
            self._set_pvw_status(self._outputs_diag_text("TELÃO · captura"))
            self._mark_proj_btn_active(getattr(self, "btn_proj_cap", None))
        else:
            self._set_pvw_status("Falha ao abrir telão da captura")

    def toggle_cap_blackout(self, on):
        """Blackout INDIVIDUAL do Monitor B (não mexe em A/C)."""
        self._cap_blackout = bool(on)
        for w in self.capture_outputs.values():
            try:
                w.set_blackout(bool(on))
            except Exception:
                pass
        self._sync_blackout_btns(
            [getattr(self, "btn_cap_blackout", None)], on)

    def close_capture_outputs(self):
        # v1.7.0: fechar/reprojetar NÃO apaga o blackout do B
        # (antes apagava: project_capture chamava isto e o
        # blackout acionado sumia sem o operador pedir). Quem
        # reseta blackout é o FECHAR SAÍDAS (programa inteiro).
        for w in list(self.capture_outputs.values()):
            try:
                w.close()
            except Exception:
                pass
        self.capture_outputs.clear()
        self._set_screen_off_state("cap", False)
        try:
            self._clear_proj_btn(getattr(self, "btn_proj_cap", None))
        except Exception:
            pass


    def emergency_escape(self):
        """Esc: se a projeção cobriu o moderador (ex.: 'todos os monitores'),
        fecha SÓ a saída nesse monitor e devolve a mesa de controle.
        Os outros monitores continuam projetando e seguem nos controles normais.
        Se não houver saída no moderador, zera o cronômetro.
        """
        mod = self._moderator_screen_index()
        closed = 0
        try:
            closed = self._close_outputs_on_screen(mod)
        except Exception as e:
            print("[emergency_escape]", e)
            closed = 0

        # garante mesa visível no moderador
        try:
            if self.isMinimized():
                self.showNormal()
            self.show()
            self.raise_()
            self.activateWindow()
        except Exception:
            pass

        if closed:
            try:
                if not self.outputs:
                    for name in ("btn_proj_crono", "btn_proj_clock", "btn_proj_both"):
                        self._clear_proj_btn(getattr(self, name, None))
                if not getattr(self, "weekday_outputs", None):
                    self._clear_proj_btn(getattr(self, "btn_proj_weekday", None))
                if not getattr(self, "capture_outputs", None):
                    self._clear_proj_btn(getattr(self, "btn_proj_cap", None))
            except Exception:
                pass
            try:
                self._set_pvw_status(
                    f"Esc · mesa liberada (monitor {mod + 1}) · outros telões seguem ativos"
                )
            except Exception:
                pass
            return

        # nada cobrindo o moderador → zerar cronômetro
        try:
            self.reset()
        except Exception:
            pass

    def open_all_outputs(self):
        """Botão universal de saídas: projeta tudo de uma vez —
        cronômetro+relógio (Juntos), dia da semana e captura,
        cada um no monitor roteado na sua seção. Religa também as
        telas desligadas individualmente (botões voltam ao amarelo)."""
        self._reset_all_screen_off()
        try:
            self.project("both")
        except Exception as e:
            print("[open outputs both]", e)
        try:
            self.project_weekday()
        except Exception as e:
            print("[open outputs weekday]", e)
        try:
            self.project_capture()
        except Exception as e:
            print("[open outputs capture]", e)
        self._keep_panel_operable()
        self._set_pvw_status(self._outputs_diag_text("SAÍDAS ABERTAS"))

    def close_all_outputs(self):
        """■ FECHAR SAÍDAS: fecha TODAS as janelas de saída abertas —
        cronômetro/relógio, dia da semana E captura (v1.4.3: a captura
        faltava aqui e ficava aberta no telão, dando a impressão de que
        o botão não funcionava). Também fecha qualquer janela de saída
        órfã (fora dos dicionários). Nunca fecha o painel de controle;
        ABRIR SAÍDAS pode reabrir tudo depois."""
        seen = set()

        def _close_win(w):
            if w is None or id(w) in seen:
                return
            seen.add(id(w))
            try:
                timer = getattr(w, "_timer", None)
                if timer is not None:
                    timer.stop()
            except Exception:
                pass
            try:
                w.hide()
            except Exception:
                pass
            try:
                w.close()
            except Exception:
                pass

        for dct in (getattr(self, "outputs", {}),
                    getattr(self, "weekday_outputs", {}),
                    getattr(self, "capture_outputs", {})):
            for w in list((dct or {}).values()):
                _close_win(w)
            try:
                dct.clear()
            except Exception:
                pass
        # órfãs: janela de saída visível que perdeu a referência
        try:
            for w in QApplication.topLevelWidgets():
                if isinstance(w, (OutputDisplay, WeekdayOutput, CaptureOutput)):
                    _close_win(w)
        except Exception:
            pass
        # estados de blackout voltam ao normal (fechar ≠ blackout)
        self._blackout = False
        self._cap_blackout = False
        self.weekday_blackout = False
        self._sync_blackout_btns(self._blackout_btns_a(), False)
        self._sync_blackout_btns(
            [getattr(self, "btn_weekday_blackout", None),
             getattr(self, "btn_cap_blackout", None)], False)
        try:
            self._clear_all_proj_btns()
        except Exception:
            pass
        # fechar tudo ≠ desligar individual: botões voltam ao amarelo
        self._reset_all_screen_off()
        self._set_pvw_status("PVW · nada projetado no telão")
        # painel continua aberto e operável
        try:
            if self.isMinimized():
                self.showNormal()
            self.show()
            self.raise_()
            self.activateWindow()
        except Exception:
            pass


    def _on_expired_option(self, checked):
        self.auto_expired_screen = bool(checked)
        if not checked:
            self.clear_expired_screen()

    def force_expired_screen(self):
        self.expired_active = True
        self.running = False
        # inicia contagem crescente do tempo excedente (acima de TEMPO ESGOTADO)
        self.overtime_seconds = 0.0
        self.overtime_running = True
        try:
            self.btn_play.setStyleSheet("")
        except Exception:
            pass
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass


    def _layout_crono_for_aviso(self, active: bool):
        """Com aviso ligado: sobe o cronômetro para o topo (limite máximo da tela).
        Com aviso desligado: devolve o cronômetro ao centro (ou posição salva)."""
        try:
            if active:
                # salva posição atual só na primeira vez que o aviso sobe
                if getattr(self, "_pos_crono_before_aviso", None) is None:
                    self._pos_crono_before_aviso = tuple(self.pos_crono)
                # topo máximo permitido pelo clamp (texto cabe sem sair da tela)
                nx, ny = clamp_norm_pos(
                    self.crono_text(), self.font_crono, 0.50, 0.0
                )
                self.pos_crono = (nx, ny)
            else:
                # restaura centro / posição anterior
                prev = getattr(self, "_pos_crono_before_aviso", None)
                if prev is not None:
                    self.pos_crono = tuple(prev)
                    self._pos_crono_before_aviso = None
                else:
                    self.pos_crono = (0.50, 0.48)
                nx, ny = clamp_norm_pos(
                    self.crono_text(), self.font_crono, *self.pos_crono
                )
                self.pos_crono = (nx, ny)
        except Exception as e:
            print("[layout crono aviso]", e)

    def _set_aviso_active(self, on: bool):
        """Liga/desliga aviso e reposiciona o cronômetro automaticamente."""
        was = bool(getattr(self, "aviso_active", False))
        on = bool(on)
        self.aviso_active = on
        if on != was:
            self._layout_crono_for_aviso(on)

    def clear_expired_screen(self):
        self.expired_active = False
        self.overtime_running = False
        self.overtime_seconds = 0.0
        self._set_aviso_active(False)
        try:
            self.btn_aviso.blockSignals(True)
            self.btn_aviso.setChecked(False)
            self.btn_aviso.blockSignals(False)
        except Exception:
            pass
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass


    def _aviso_live_text(self):
        try:
            self.aviso_text = self.edit_aviso.toPlainText()
        except Exception:
            return
        code = str(getattr(self, "aviso_lang", "pt") or "pt")
        try:
            if not isinstance(self.aviso_texts, dict):
                self.aviso_texts = {}
            self.aviso_texts[code] = self.aviso_text
        except Exception:
            pass
        # grava lista (debounce)
        try:
            if getattr(self, "_aviso_hist_timer", None) is None:
                self._aviso_hist_timer = QTimer(self)
                self._aviso_hist_timer.setSingleShot(True)
                self._aviso_hist_timer.timeout.connect(
                    lambda: self._push_history("aviso", str(getattr(self, "aviso_lang", "pt")), getattr(self, "aviso_text", ""))
                )
            self._aviso_hist_timer.start(1200)
        except Exception:
            pass
        try:
            if getattr(self, "_mem_save_timer", None) is None:
                self._mem_save_timer = QTimer(self)
                self._mem_save_timer.setSingleShot(True)
                self._mem_save_timer.timeout.connect(self._save_text_memories)
            self._mem_save_timer.start(800)
        except Exception:
            pass
        # ao vivo na tela
        try:
            live = True
            if live:
                if (self.aviso_text or "").strip():
                    self.expired_active = False
                    self._set_aviso_active(True)
                    try:
                        self.btn_aviso.setChecked(True)
                    except Exception:
                        pass
                else:
                    self._set_aviso_active(False)
                    try:
                        self.btn_aviso.setChecked(False)
                    except Exception:
                        pass
                self._refresh_text_previews("aviso")
        except Exception:
            pass

    def _aviso_live_font(self, v):
        self.aviso_font = int(v)
        try:
            nx, ny = clamp_aviso_pos(self.aviso_text, self.aviso_font, *self.pos_aviso)
            self.pos_aviso = (nx, ny)
        except Exception:
            pass
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass

    def _aviso_pick_color(self):
        c = QColorDialog.getColor(QColor(self.aviso_color), self, "Cor do aviso")
        if c.isValid():
            self.aviso_color = c.name()
            self.btn_aviso_color.setStyleSheet(
                f"background:{c.name()}; color:#111; font-weight:800;"
            )
            self.refresh_outputs()
            try:
                self.preview.update()
            except Exception:
                pass

    def _aviso_send_telao(self):
        """Envia aviso ao telão SE estiver ligado; senão só no PVW (pode escrever sem projeção)."""
        try:
            self.aviso_text = self.edit_aviso.toPlainText()
            self.aviso_font = int(self.spin_aviso_font.value())
        except Exception:
            pass
        if not (self.aviso_text or "").strip():
            return
        self.expired_active = False
        self._set_aviso_active(True)
        try:
            self.btn_aviso.setChecked(True)
        except Exception:
            pass
        # NÃO abre telão sozinho — só atualiza saídas se já existirem
        try:
            self.refresh_outputs()
        except Exception:
            pass
        try:
            self.preview.update()
        except Exception:
            pass
        try:
            if self.outputs:
                self._mark_proj_btn_active(getattr(self, "btn_aviso_telao", None))
                self._set_pvw_status("Aviso no telão + PVW")
            else:
                self._style_proj_btn_idle(getattr(self, "btn_aviso_telao", None))
                self._set_pvw_status("Aviso no PVW (telão desligado — use → Telão quando quiser projetar)")
        except Exception:
            pass

    def _aviso_hide(self):
        self._set_aviso_active(False)
        try:
            self.btn_aviso.setChecked(False)
        except Exception:
            pass
        try:
            self._clear_proj_btn(getattr(self, "btn_aviso_telao", None))
        except Exception:
            pass
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass

    def _aviso_lang_code(self):
        try:
            return self.combo_aviso_lang.currentData() or getattr(self, "aviso_lang", "pt") or "pt"
        except Exception:
            return getattr(self, "aviso_lang", "pt") or "pt"

    def _aviso_list_for_lang(self, code=None):
        code = code or self._aviso_lang_code()
        if not isinstance(self.aviso_presets, dict):
            # migração de lista antiga
            old = self.aviso_presets if isinstance(self.aviso_presets, list) else []
            self.aviso_presets = {"pt": list(old)}
        if code not in self.aviso_presets:
            self.aviso_presets[code] = []
        return self.aviso_presets[code]

    def _text_memory_dir(self):
        d = _app_data_dir()
        try:
            d.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        return d

    def _load_text_memories(self):
        """Carrega textos salvos por idioma (aviso + captura)."""
        import json
        try:
            p = getattr(self, "_aviso_texts_path", None)
            if p and Path(p).is_file():
                data = json.loads(Path(p).read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.aviso_texts = {str(k): str(v) for k, v in data.items()}
        except Exception as e:
            print("[aviso_texts load]", e)
        try:
            p = getattr(self, "_footer_cap_texts_path", None)
            if p and Path(p).is_file():
                data = json.loads(Path(p).read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.footer_cap_texts = {str(k): str(v) for k, v in data.items()}
        except Exception as e:
            print("[cap_texts load]", e)
        # aplica no editor o texto do idioma atual (sem apagar se vazio e já houver algo na caixa)
        try:
            code = str(getattr(self, "aviso_lang", "pt") or "pt")
            mem = (self.aviso_texts or {}).get(code, "")
            if (mem or "").strip():
                self.edit_aviso.blockSignals(True)
                self.edit_aviso.setPlainText(mem)
                self.edit_aviso.blockSignals(False)
                self.aviso_text = mem
        except Exception:
            pass
        try:
            code = str(getattr(self, "footer_cap_lang", "pt") or "pt")
            mem = (self.footer_cap_texts or {}).get(code, "")
            if (mem or "").strip():
                self.edit_footer_cap.blockSignals(True)
                self.edit_footer_cap.setPlainText(mem)
                self.edit_footer_cap.blockSignals(False)
                self.footer_cap_text = mem
        except Exception:
            pass

    def _save_text_memories(self):
        """Persiste memória das frases por idioma."""
        import json
        try:
            self._text_memory_dir()
            # snapshot dos editores atuais
            try:
                ac = str(getattr(self, "aviso_lang", "pt") or "pt")
                if not isinstance(self.aviso_texts, dict):
                    self.aviso_texts = {}
                self.aviso_texts[ac] = self.edit_aviso.toPlainText()
            except Exception:
                pass
            try:
                cc = str(getattr(self, "footer_cap_lang", "pt") or "pt")
                if not isinstance(self.footer_cap_texts, dict):
                    self.footer_cap_texts = {}
                self.footer_cap_texts[cc] = self.edit_footer_cap.toPlainText()
            except Exception:
                pass
            p = getattr(self, "_aviso_texts_path", None)
            if p:
                Path(p).write_text(
                    json.dumps(self.aviso_texts or {}, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            p2 = getattr(self, "_footer_cap_texts_path", None)
            if p2:
                Path(p2).write_text(
                    json.dumps(self.footer_cap_texts or {}, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
        except Exception as e:
            print("[text memory save]", e)

    def _remember_phrase(self, kind, code, text):
        """Guarda frase não vazia na memória do idioma (+ preset se novo)."""
        text = (text or "").strip()
        if not text:
            return
        code = str(code or "pt")
        if kind == "aviso":
            if not isinstance(self.aviso_texts, dict):
                self.aviso_texts = {}
            self.aviso_texts[code] = text
            # também na lista de presets desse idioma
            try:
                lst = self._aviso_list_for_lang(code)
                if text not in lst:
                    lst.append(text)
                    self._aviso_save_presets_file()
                    self._aviso_refresh_preset_combo()
            except Exception:
                pass
        else:
            if not isinstance(self.footer_cap_texts, dict):
                self.footer_cap_texts = {}
            self.footer_cap_texts[code] = text


    def _refresh_text_previews(self, channel="both"):
        """Atualiza só os PVWs — funciona com telão ligado ou desligado."""
        if channel in ("both", "aviso"):
            try:
                self.preview.update()
            except Exception:
                pass
            try:
                self.refresh_outputs()  # no-op visual se não houver saídas
            except Exception:
                pass
        if channel in ("both", "cap"):
            # durante digitação, não força repaint de todos os outputs
            if getattr(self, "_cap_text_edit_busy", False):
                try:
                    self.preview_capture.update()
                except Exception:
                    pass
                return
            try:
                self.preview_capture.update()
            except Exception:
                pass
            try:
                for w in list(getattr(self, "capture_outputs", {}).values()):
                    w.update()
            except Exception:
                pass

    def _channel_history(self, channel, code=None):
        """Lista de frases gravadas por canal (aviso|cap) e idioma."""
        if channel == "aviso":
            if not isinstance(getattr(self, "aviso_presets", None), dict):
                self.aviso_presets = {}
            code = code or str(getattr(self, "aviso_lang", "pt") or "pt")
            if code not in self.aviso_presets:
                self.aviso_presets[code] = []
            return self.aviso_presets[code]
        if not isinstance(getattr(self, "footer_cap_presets", None), dict):
            self.footer_cap_presets = {}
        code = code or str(getattr(self, "footer_cap_lang", "pt") or "pt")
        if code not in self.footer_cap_presets:
            self.footer_cap_presets[code] = []
        return self.footer_cap_presets[code]

    def _push_history(self, channel, code, text):
        """Grava na lista tudo que for escrito (sem duplicar o último)."""
        text = (text or "").strip()
        if not text:
            return
        lst = self._channel_history(channel, code)
        if not lst or lst[-1] != text:
            if text in lst:
                lst.remove(text)
            lst.append(text)
            # limita histórico
            if len(lst) > 80:
                del lst[:-80]
        try:
            if channel == "aviso":
                self._aviso_save_presets_file()
                self._aviso_refresh_preset_combo()
            else:
                self._cap_save_presets_file()
                self._cap_refresh_preset_combo()
        except Exception:
            pass

    def _switch_channel_lang(self, channel, new_code, from_main=False):
        """
        Troca de idioma SEM travar a UI:
        1) salva texto do idioma antigo
        2) aplica memória ou tradução OFFLINE na hora
        3) se precisar de online, traduz em thread e atualiza depois
        """
        new_code = str(new_code or "pt")
        if channel == "aviso":
            old_code = str(getattr(self, "aviso_lang", "pt") or "pt")
            edit = getattr(self, "edit_aviso", None)
            store = getattr(self, "aviso_texts", None)
            if not isinstance(store, dict):
                store = {}
                self.aviso_texts = store
        else:
            old_code = str(getattr(self, "footer_cap_lang", "pt") or "pt")
            edit = getattr(self, "edit_footer_cap", None)
            store = getattr(self, "footer_cap_texts", None)
            if not isinstance(store, dict):
                store = {}
                self.footer_cap_texts = store

        try:
            cur = edit.toPlainText() if edit is not None else ""
        except Exception:
            cur = ""

        if new_code != old_code:
            store[old_code] = cur
            try:
                self._push_history(channel, old_code, cur)
            except Exception:
                pass

        txt = ""
        need_online = False
        if new_code != old_code and (cur or "").strip():
            # 1) memória já traduzida deste idioma
            mem = (store.get(new_code) or "").strip()
            # 2) offline instantâneo (sem rede)
            off = None
            try:
                off = _offline_translate(cur, old_code, new_code)
            except Exception:
                off = None
            if off and str(off).strip():
                txt = str(off).strip()
            elif mem and mem != cur.strip():
                # usa memória se parece tradução anterior
                txt = mem
            else:
                # aplica original já e traduz online em background
                txt = cur.strip()
                need_online = True
            store[new_code] = txt
            try:
                self._push_history(channel, new_code, txt)
            except Exception:
                pass
        else:
            txt = (store.get(new_code) or cur or "").strip()
            if not txt:
                txt = cur
            store[new_code] = txt

        self._apply_channel_lang_ui(channel, new_code, store, txt, from_main=from_main)

        if need_online and (cur or "").strip() and new_code != old_code:
            try:
                self._set_pvw_status("Traduzindo em segundo plano…")
            except Exception:
                pass
            self._translate_async(channel, cur, old_code, new_code)

    def _apply_channel_lang_ui(self, channel, new_code, store, txt, from_main=False):
        """Aplica texto/idioma nos widgets (sempre na thread da UI)."""
        if channel == "aviso":
            self.aviso_lang = new_code
            self.aviso_texts = store
            self.aviso_text = txt or ""
            try:
                self.edit_aviso.setPlaceholderText(sys_str(new_code, "aviso_ph"))
            except Exception:
                pass
            try:
                self.edit_aviso.blockSignals(True)
                self.edit_aviso.setPlainText(txt or "")
                self.edit_aviso.blockSignals(False)
            except Exception:
                pass
            try:
                self._aviso_refresh_preset_combo()
            except Exception:
                pass
            try:
                if (txt or "").strip():
                    self.expired_active = False
                    self._set_aviso_active(True)
                    try:
                        self.btn_aviso.setChecked(True)
                    except Exception:
                        pass
                self._refresh_text_previews("aviso")
            except Exception:
                pass
        else:
            self.footer_cap_lang = new_code
            self.footer_cap_texts = store
            self.footer_cap_text = txt or ""
            try:
                self.edit_footer_cap.setPlaceholderText(sys_str(new_code, "cap_ph"))
            except Exception:
                pass
            try:
                self.edit_footer_cap.blockSignals(True)
                self.edit_footer_cap.setPlainText(txt or "")
                self.edit_footer_cap.blockSignals(False)
            except Exception:
                pass
            try:
                self._cap_refresh_preset_combo()
            except Exception:
                pass
            try:
                if (txt or "").strip():
                    self.footer_cap_active = True
                    if hasattr(self, "chk_footer_cap"):
                        self.chk_footer_cap.blockSignals(True)
                        self.chk_footer_cap.setChecked(True)
                        self.chk_footer_cap.blockSignals(False)
                self._refresh_text_previews("cap")
            except Exception:
                pass

        try:
            # grava memória sem bloquear (timer já existe em outros fluxos)
            if getattr(self, "_mem_save_timer", None) is None:
                self._mem_save_timer = QTimer(self)
                self._mem_save_timer.setSingleShot(True)
                self._mem_save_timer.timeout.connect(self._save_text_memories)
            self._mem_save_timer.start(500)
        except Exception:
            try:
                self._save_text_memories()
            except Exception:
                pass
        if not from_main:
            try:
                name = lang_pack(new_code).get("name", new_code)
                label = "Aviso" if channel == "aviso" else "Captura"
                self._set_pvw_status(f"{label} · {name} (PVW — telão opcional)")
            except Exception:
                pass

    def _translate_async(self, channel, text, src_lang, dst_lang):
        """Tradução online em thread — UI permanece fluida."""
        try:
            from concurrent.futures import ThreadPoolExecutor
        except Exception:
            # fallback: só offline, já aplicado
            return
        if not hasattr(self, "_translate_pool") or self._translate_pool is None:
            try:
                self._translate_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="tr")
            except Exception:
                return
        # token para descartar resultado se o usuário mudou de idioma de novo
        tok = int(getattr(self, "_translate_tok", 0) or 0) + 1
        self._translate_tok = tok
        channel = str(channel)
        src_lang = str(src_lang)
        dst_lang = str(dst_lang)
        text = str(text or "")

        def _job():
            try:
                return translate_text(text, src_lang, dst_lang, prefer_offline=False, online=True)
            except Exception:
                return text

        def _done(fut, ch=channel, dst=dst_lang, token=tok, original=text):
            try:
                result = fut.result(timeout=0.05)
            except Exception:
                return
            # agenda na thread da UI
            try:
                QTimer.singleShot(0, lambda: self._on_translate_done(ch, dst, result, token, original))
            except Exception:
                pass

        try:
            fut = self._translate_pool.submit(_job)
            fut.add_done_callback(_done)
        except Exception as e:
            print("[translate async]", e)

    def _on_translate_done(self, channel, dst_lang, result, token, original):
        """Recebe tradução online e aplica se o idioma ainda for o mesmo."""
        try:
            if int(getattr(self, "_translate_tok", 0) or 0) != int(token):
                return  # idioma mudou de novo
        except Exception:
            return
        result = (result or "").strip()
        if not result or result == (original or "").strip():
            try:
                self._set_pvw_status("Tradução: usando texto original (sem rede/frase conhecida)")
            except Exception:
                pass
            return
        # confirma idioma atual do canal
        if channel == "aviso":
            if str(getattr(self, "aviso_lang", "") or "") != str(dst_lang):
                return
            store = getattr(self, "aviso_texts", None)
            if not isinstance(store, dict):
                store = {}
            store[dst_lang] = result
            self._apply_channel_lang_ui("aviso", dst_lang, store, result, from_main=True)
        else:
            if str(getattr(self, "footer_cap_lang", "") or "") != str(dst_lang):
                return
            store = getattr(self, "footer_cap_texts", None)
            if not isinstance(store, dict):
                store = {}
            store[dst_lang] = result
            self._apply_channel_lang_ui("cap", dst_lang, store, result, from_main=True)
        try:
            self._push_history(channel, dst_lang, result)
        except Exception:
            pass
        try:
            name = lang_pack(dst_lang).get("name", dst_lang)
            label = "Aviso" if channel == "aviso" else "Captura"
            self._set_pvw_status(f"{label} · traduzido · {name}")
        except Exception:
            pass

    def _apply_aviso_lang(self, new_code, from_main=False):
        self._switch_channel_lang("aviso", new_code, from_main=from_main)

    def _apply_cap_lang(self, new_code, from_main=False):
        self._switch_channel_lang("cap", new_code, from_main=from_main)

    def _on_aviso_lang_changed(self, *_):
        if getattr(self, "_lang_switch_lock", False):
            return
        try:
            new_code = self.combo_aviso_lang.currentData() or "pt"
        except Exception:
            new_code = "pt"
        self._lang_switch_lock = True
        try:
            self._switch_channel_lang("aviso", str(new_code), from_main=False)
        finally:
            self._lang_switch_lock = False

    def _on_cap_lang_changed(self, *_):
        if getattr(self, "_lang_switch_lock", False):
            return
        try:
            new_code = self.combo_cap_lang.currentData() or "pt"
        except Exception:
            new_code = "pt"
        self._lang_switch_lock = True
        try:
            self._switch_channel_lang("cap", str(new_code), from_main=False)
        finally:
            self._lang_switch_lock = False

    def _aviso_load_presets_file(self):
        try:
            import json
            p = self._aviso_presets_path
            if p.is_file():
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.aviso_presets = {
                        str(k): [str(x) for x in (v or []) if str(x).strip()]
                        for k, v in data.items()
                        if isinstance(v, list)
                    }
                elif isinstance(data, list):
                    # formato antigo: lista única → português
                    self.aviso_presets = {"pt": [str(x) for x in data if str(x).strip()]}
                else:
                    self.aviso_presets = {}
            if not isinstance(self.aviso_presets, dict):
                self.aviso_presets = {}
            self._aviso_refresh_preset_combo()
        except Exception as e:
            print("[aviso presets]", e)

    def _aviso_save_presets_file(self):
        try:
            import json
            p = self._aviso_presets_path
            p.parent.mkdir(parents=True, exist_ok=True)
            if not isinstance(self.aviso_presets, dict):
                self.aviso_presets = {"pt": list(self.aviso_presets or [])}
            p.write_text(json.dumps(self.aviso_presets, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            print("[aviso save]", e)

    def _aviso_refresh_preset_combo(self):
        try:
            self.combo_aviso_preset.clear()
            lst = self._aviso_list_for_lang()
            for i, txt in enumerate(lst):
                label = txt.replace("\n", " · ")
                if len(label) > 60:
                    label = label[:57] + "…"
                self.combo_aviso_preset.addItem(f"{i+1}. {label}", i)
        except Exception:
            pass

    def _cap_save_presets_file(self):
        try:
            import json
            p = getattr(self, "_footer_cap_presets_path", None)
            if not p:
                return
            Path(p).parent.mkdir(parents=True, exist_ok=True)
            if not isinstance(self.footer_cap_presets, dict):
                self.footer_cap_presets = {}
            Path(p).write_text(json.dumps(self.footer_cap_presets, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            print("[cap presets save]", e)

    def _cap_load_presets_file(self):
        try:
            import json
            p = getattr(self, "_footer_cap_presets_path", None)
            if p and Path(p).is_file():
                data = json.loads(Path(p).read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self.footer_cap_presets = {
                        str(k): [str(x) for x in (v or []) if str(x).strip()]
                        for k, v in data.items() if isinstance(v, list)
                    }
            if not isinstance(self.footer_cap_presets, dict):
                self.footer_cap_presets = {}
            self._cap_refresh_preset_combo()
        except Exception as e:
            print("[cap presets load]", e)

    def _cap_refresh_preset_combo(self):
        try:
            self.combo_cap_preset.clear()
            lst = self._channel_history("cap")
            for i, txt in enumerate(lst):
                label = txt.replace("\n", " · ")
                if len(label) > 60:
                    label = label[:57] + "…"
                self.combo_cap_preset.addItem(f"{i+1}. {label}", i)
        except Exception:
            pass

    def _cap_save_preset(self):
        try:
            txt = (self.edit_footer_cap.toPlainText() or "").strip()
        except Exception:
            txt = ""
        if not txt:
            return
        code = str(getattr(self, "footer_cap_lang", "pt") or "pt")
        self._push_history("cap", code, txt)
        self._set_pvw_status(f"Frase captura salva ({code})")

    def _cap_load_preset(self):
        try:
            i = self.combo_cap_preset.currentData()
            if i is None:
                return
            lst = self._channel_history("cap")
            txt = lst[int(i)]
            self.edit_footer_cap.setPlainText(txt)
            self.footer_cap_text = txt
            self.footer_cap_active = True
            try:
                self.chk_footer_cap.setChecked(True)
            except Exception:
                pass
            self.preview_capture.update()
            for w in list(getattr(self, "capture_outputs", {}).values()):
                w.update()
        except Exception as e:
            print("[cap load]", e)

    def _cap_del_preset(self):
        try:
            i = self.combo_cap_preset.currentData()
            if i is None:
                return
            lst = self._channel_history("cap")
            i = int(i)
            if 0 <= i < len(lst):
                lst.pop(i)
                self._cap_save_presets_file()
                self._cap_refresh_preset_combo()
        except Exception as e:
            print("[cap del]", e)

    def _aviso_save_preset(self):
        try:
            txt = (self.edit_aviso.toPlainText() or "").strip()
        except Exception:
            txt = ""
        if not txt:
            return
        lst = self._aviso_list_for_lang()
        lst.append(txt)
        self._aviso_save_presets_file()
        self._aviso_refresh_preset_combo()
        code = self._aviso_lang_code()
        self._set_pvw_status(f"Frase salva em {code} ({len(lst)})")

    def _aviso_load_preset(self):
        try:
            i = self.combo_aviso_preset.currentData()
            if i is None:
                return
            lst = self._aviso_list_for_lang()
            txt = lst[int(i)]
            self.edit_aviso.setPlainText(txt)
            self.aviso_text = txt
            if True:  # aviso sempre ao vivo
                self._set_aviso_active(True)
                self.refresh_outputs()
                self.preview.update()
        except Exception as e:
            print("[aviso load]", e)

    def _aviso_del_preset(self):
        try:
            i = self.combo_aviso_preset.currentData()
            if i is None:
                return
            i = int(i)
            lst = self._aviso_list_for_lang()
            if 0 <= i < len(lst):
                lst.pop(i)
                self._aviso_save_presets_file()
                self._aviso_refresh_preset_combo()
        except Exception as e:
            print("[aviso del]", e)

    def toggle_aviso(self, checked=None):
        """Botão Aviso: abre textbox (texto + tamanho + cor) e exibe no telão."""
        from PySide6.QtWidgets import QDialog, QTextEdit, QDialogButtonBox, QFormLayout

        # Clique para desligar (botão estava marcado e agora desmarca)
        try:
            is_on = bool(self.btn_aviso.isChecked()) if checked is None else bool(checked)
        except Exception:
            is_on = True
        if not is_on and getattr(self, "aviso_active", False):
            self._set_aviso_active(False)
            self.refresh_outputs()
            try:
                self.preview.update()
            except Exception:
                pass
            self._set_pvw_status("Aviso desligado")
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("Aviso — texto no telão do cronômetro")
        dlg.resize(480, 280)
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel("Escreva o aviso que aparece no PVW e no telão:"))
        edit = QTextEdit()
        edit.setPlaceholderText("Ex.: INTERVALO · 10 MINUTOS")
        edit.setPlainText(getattr(self, "aviso_text", "") or "AVISO")
        edit.setMinimumHeight(110)
        lay.addWidget(edit)

        form = QFormLayout()
        spin = QSpinBox()
        spin.setRange(24, 900)
        spin.setValue(int(getattr(self, "aviso_font", 96) or 96))
        spin.setSuffix(" px")
        form.addRow("Tamanho da fonte", spin)
        btn_col = QPushButton("Escolher cor")
        col = QColor(getattr(self, "aviso_color", "#FFEE88"))
        btn_col.setStyleSheet(f"background:{col.name()}; color:#111; font-weight:800; min-height:28px;")

        def _pick():
            nonlocal col
            c = QColorDialog.getColor(col, dlg, "Cor do aviso")
            if c.isValid():
                col = c
                btn_col.setStyleSheet(
                    f"background:{c.name()}; color:#111; font-weight:800; min-height:28px;"
                )

        btn_col.clicked.connect(_pick)
        form.addRow("Cor do texto", btn_col)
        lay.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("Mostrar no telão")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        lay.addWidget(buttons)

        if dlg.exec() != QDialog.Accepted:
            try:
                self.btn_aviso.blockSignals(True)
                self.btn_aviso.setChecked(bool(getattr(self, "aviso_active", False)))
                self.btn_aviso.blockSignals(False)
            except Exception:
                pass
            return

        txt = (edit.toPlainText() or "").strip()
        if not txt:
            self._set_aviso_active(False)
            try:
                self.btn_aviso.setChecked(False)
            except Exception:
                pass
            self.refresh_outputs()
            return

        self.aviso_text = txt
        self.aviso_font = int(spin.value())
        self.aviso_color = col.name()
        self.expired_active = False
        self._set_aviso_active(True)
        try:
            self.btn_aviso.blockSignals(True)
            self.btn_aviso.setChecked(True)
            self.btn_aviso.blockSignals(False)
        except Exception:
            pass
        self.refresh_outputs()
        try:
            self.preview.update()
        except Exception:
            pass
        self._set_pvw_status("Aviso ativo no telão")

    def weekday_text(self):
        names = lang_pack(getattr(self, "ui_lang", "pt"))["weekdays_full"]
        return names[datetime.now().weekday()]

    def weekday_date_text(self):
        now = datetime.now()
        fmt = "dmy"
        try:
            fmt = self.combo_date_fmt.currentData() or "dmy"
        except Exception:
            pass
        pack = lang_pack(getattr(self, "ui_lang", "pt"))
        months = pack["months_lower"]
        if fmt == "dm":
            return f"{now.day:02d}/{now.month:02d}"
        if fmt == "long":
            of = pack.get("of") or ""
            if of:
                return f"{now.day} {of} {months[now.month]}"
            # chinês / alemão: dia + mês sem preposição
            code = getattr(self, "ui_lang", "pt")
            if code == "zh":
                return f"{now.month}月{now.day}日"
            if code == "de":
                return f"{now.day}. {months[now.month]}"
            return f"{now.day} {months[now.month]}"
        return f"{now.day:02d}/{now.month:02d}/{now.year}"

    def _weekday_compose(self, *_):
        try:
            self.weekday_show_name = self.chk_weekday_name.isChecked()
            self.weekday_show_date = self.chk_weekday_date.isChecked()
            self.weekday_show_time = self.chk_weekday_time.isChecked()
            self.weekday_date_size = int(self.spin_weekday_date_size.value())
            self.weekday_time_size = int(self.spin_weekday_time_size.value())
        except Exception:
            pass
        self._update_weekday_preview_label()
        try:
            if hasattr(self, "preview_compose"):
                self.preview_compose.update()
        except Exception:
            pass
        for w in self.weekday_outputs.values():
            try:
                w.update()
            except Exception:
                pass

    def _update_weekday_preview_label(self):
        try:
            if hasattr(self, "preview_compose"):
                self.preview_compose.update()
        except Exception:
            pass







    def _weekday_style(self, *_):
        try:
            self.weekday_font_size = int(self.spin_weekday_size.value())
            self.weekday_font_family = self.combo_weekday_font.currentText() or "Segoe UI"
            self.weekday_bold = self.chk_weekday_bold.isChecked()
            self.weekday_italic = self.chk_weekday_italic.isChecked()
        except Exception:
            pass
        self._weekday_compose()

    def _weekday_text_toggled(self, on):
        self.weekday_text_active = bool(on)
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass

    def _weekday_text_changed(self):
        try:
            self.weekday_text_content = self.edit_weekday_text.toPlainText()
        except Exception:
            pass
        if not getattr(self, "weekday_text_active", False):
            # ativa automaticamente ao digitar
            try:
                self.chk_weekday_text.blockSignals(True)
                self.chk_weekday_text.setChecked(True)
                self.chk_weekday_text.blockSignals(False)
                self.weekday_text_active = True
            except Exception:
                self.weekday_text_active = True
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass

    def _weekday_text_font_changed(self, v):
        try:
            self.weekday_text_font = max(16, min(300, int(v)))
        except Exception:
            pass
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass

    def _weekday_text_pick_color(self):
        c = QColorDialog.getColor(QColor(self.weekday_text_color), self, "Cor do texto (Painel C)")
        if c.isValid():
            self.weekday_text_color = c.name()
            try:
                self.btn_weekday_text_color.setStyleSheet(
                    f"background:{self.weekday_text_color}; color:#111; font-weight:800; padding:4px 10px;"
                )
            except Exception:
                pass
            try:
                self.preview_compose.update()
                for w in self.weekday_outputs.values():
                    w.update()
            except Exception:
                pass

    def _weekday_text_style_changed(self, *_):
        try:
            self.weekday_text_family = self.combo_weekday_text_font.currentText() or "Segoe UI"
            self.weekday_text_bold = self.chk_weekday_text_bold.isChecked()
            self.weekday_text_italic = self.chk_weekday_text_italic.isChecked()
            self.weekday_text_underline = self.chk_weekday_text_underline.isChecked()
            self.weekday_text_align = self.combo_weekday_text_align.currentData() or "center"
        except Exception:
            pass
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass

    def _set_weekday_part_color(self, part, color_name):
        """Cor individual: part = day | date | time (v1.7.1)."""
        col = QColor(str(color_name or ""))
        if not col.isValid():
            return False
        name = col.name()
        attr = {"day": "weekday_color", "date": "weekday_date_color",
                "time": "weekday_time_color"}[part]
        btn_attr = {"day": "btn_weekday_color",
                    "date": "btn_weekday_date_color",
                    "time": "btn_weekday_time_color"}[part]
        setattr(self, attr, name)
        fg = "#000" if col.lightness() > 140 else "#FFF"
        try:
            getattr(self, btn_attr).setStyleSheet(
                f"background:{name}; color:{fg}; font-weight:800;")
        except Exception:
            pass
        self._weekday_style()
        try:
            self.preview_compose.update()
            for w in self.weekday_outputs.values():
                w.update()
        except Exception:
            pass
        return True

    def _pick_weekday_part_color(self, part):
        titles = {"day": "Cor do dia da semana",
                  "date": "Cor da data", "time": "Cor do relógio"}
        cur = {"day": self.weekday_color,
               "date": getattr(self, "weekday_date_color", "#FFCC66"),
               "time": getattr(self, "weekday_time_color", "#FFCC66")}[part]
        col = QColorDialog.getColor(QColor(cur), self, titles[part])
        if col.isValid():
            self._set_weekday_part_color(part, col.name())

    def cycle_weekday_color(self):
        self._color_idx_weekday = (self._color_idx_weekday + 1) % len(self.COLORS)
        self._set_weekday_part_color(
            "day", self.COLORS[self._color_idx_weekday])

    def pick_weekday_color(self):
        self._pick_weekday_part_color("day")

    def project_weekday(self):
        self._set_screen_off_state("weekday", False)
        idxs = self._monitor_indices(self.combo_weekday_mon)
        self.close_weekday()
        for i in idxs:
            w = WeekdayOutput(self)
            w.set_blackout(self.weekday_blackout)
            w.show_on_screen(i, fullscreen=True)
            self.weekday_outputs[f"wd_{i}"] = w
        self._keep_panel_operable()
        self._set_pvw_status(self._outputs_diag_text("TELÃO · dia da semana"))
        self._mark_proj_btn_active(getattr(self, "btn_proj_weekday", None))

    def toggle_weekday_blackout(self, on):
        """Blackout INDIVIDUAL do Monitor C (não mexe em A/B)."""
        self.weekday_blackout = bool(on)
        for w in self.weekday_outputs.values():
            try:
                w.set_blackout(self.weekday_blackout)
            except Exception:
                pass
        self._sync_blackout_btns(
            [getattr(self, "btn_weekday_blackout", None)], on)

    def close_weekday(self):
        for w in list(self.weekday_outputs.values()):
            try:
                w.close()
            except Exception:
                pass
        self.weekday_outputs.clear()
        self._set_screen_off_state("weekday", False)
        # v1.7.0: blackout do C preservado ao fechar/reprojetar
        # (só o FECHAR SAÍDAS reseta os blackouts)
        try:
            self._clear_proj_btn(getattr(self, "btn_proj_weekday", None))
        except Exception:
            pass

    def _refresh_pvw_guides(self, *_):
        try:
            self.preview.update()
        except Exception:
            pass
        try:
            self.preview_compose.update()
        except Exception:
            pass

    def mostrar_autor(self):
        """Diálogo Sobre — texto completo sem corte."""
        dlg = QDialog(self)
        dlg.setWindowTitle("Sobre — A Media Cronômetro")
        dlg.setMinimumSize(440, 500)
        dlg.resize(480, 540)
        dlg.setStyleSheet("QDialog{background:#12081f;}")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea{background:transparent; border:none;}")
        body = QWidget()
        body.setStyleSheet("background:transparent;")
        bl = QVBoxLayout(body)
        bl.setSpacing(8)
        lbl = QLabel(
            "<h2 style='color:#ff8c00; margin:0;'>Alan Hércules Alves Ferreira</h2>"
            "<p style='color:#b388ff;'><b>Autor / Proprietário</b><br>"
            "A Media Presenter · Cronômetro &amp; Relógio · 2026</p>"
            "<p style='color:#eee;'>Brasileiro<br>"
            "Nascido em 10 de maio de 1980<br>"
            "Niterói — RJ</p>"
            "<p style='color:#ff8c00;'><b>Formação e atuação</b></p>"
            "<ul style='color:#eee;'>"
            "<li>Professor de Educação Digital</li>"
            "<li>Professor de Matemática</li>"
            "<li>Técnico de Áudio Visual</li>"
            "<li>Tecnólogo em Redes de Computadores</li>"
            "<li>Telecomunicação</li>"
            "<li>Técnico em Informática</li>"
            "</ul>"
            "<p style='color:#eee;'>Instagram: <b style='color:#ff8c00;'>@alan.coruja</b><br>"
            "TikTok: <b style='color:#ff8c00;'>@corujaxsoundentertainmen</b></p>"
            "<hr style='border-color:#4a235a;'>"
            "<p style='color:#C0C8D0;'>Produto comercializado sob valor simbólico "
            "de apoio ao desenvolvedor.<br>Obrigado por contribuir com o projeto.</p>"
        )
        lbl.setTextFormat(Qt.RichText)
        lbl.setWordWrap(True)
        lbl.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        lbl.setStyleSheet("color:#eee; font-size:13px;")
        bl.addWidget(lbl)
        bl.addStretch(1)
        scroll.setWidget(body)
        lay.addWidget(scroll, 1)
        btn = QPushButton("OK")
        btn.setMinimumHeight(34)
        btn.setStyleSheet(
            "QPushButton{background:#4a235a; color:#ff8c00; border:1px solid #7b2cbf;"
            " border-radius:6px; padding:6px 18px; font-weight:bold;}"
            "QPushButton:hover{background:#5a336a;}"
        )
        btn.clicked.connect(dlg.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(btn)
        lay.addLayout(row)
        dlg.exec()

    def toggle_main_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _set_pvw_status(self, text):
        try:
            self.lbl_pvw_status.setText(str(text))
        except Exception:
            pass

    def resizeEvent(self, event):
        super().resizeEvent(event)
        try:
            self._adapt_layout_to_size()
        except Exception:
            pass
        try:
            # segunda passada após o layout: a largura do viewport do
            # scroll só fica correta depois da redistribuição dos painéis.
            QTimer.singleShot(0, self._adapt_layout_to_size)
        except Exception:
            pass

    def _apply_balanced_splitters(self):
        """Abre controles + PVWs equilibrados, sem cortar painéis."""
        try:
            # Trava colapso e define handles
            for name in ("_splitter", "_pvw_top_split", "_pvw_split"):
                sp = getattr(self, name, None)
                if sp is None:
                    continue
                sp.setChildrenCollapsible(False)
                sp.setHandleWidth(8)

            # Coluna esquerda | direita — exatamente meio a meio
            if hasattr(self, "_splitter") and self._splitter is not None:
                w0 = self._splitter.widget(0)
                if w0 is not None:
                    # v1.3.1: mínimo baixo — o piso de 360 px impedia o 50/50
                    # real em janelas estreitas e espremia os monitores.
                    w0.setMinimumWidth(280)
                    w0.setMaximumWidth(16777215)
                # v1.3.1: metade exata da largura real do splitter, sem piso.
                total_w = self._splitter.width() or 800
                half = total_w // 2
                # garante 50/50 (diferença de 1 px se ímpar)
                left_w = half
                right_w = total_w - half
                self._splitter.setSizes([left_w, right_w])
                self._splitter.setStretchFactor(0, 1)
                self._splitter.setStretchFactor(1, 1)

            # Monitores A | B = 50/50
            if hasattr(self, "_pvw_top_split") and self._pvw_top_split is not None:
                total_tw = max(240, self._pvw_top_split.width())
                half = max(120, total_tw // 2)
                self._pvw_top_split.setSizes([half, half])
                self._pvw_top_split.setStretchFactor(0, 1)
                self._pvw_top_split.setStretchFactor(1, 1)

            # Topo (A+B) 58% | Monitor C 42%
            if hasattr(self, "_pvw_split") and self._pvw_split is not None:
                total_h = max(280, self._pvw_split.height())
                top_h = max(160, int(total_h * 0.58))
                bot_h = max(120, total_h - top_h)
                self._pvw_split.setSizes([top_h, bot_h])
                self._pvw_split.setStretchFactor(0, 58)
                self._pvw_split.setStretchFactor(1, 42)
        except Exception:
            pass

        # PVWs sem teto artificial
        for name in ("preview", "preview_capture", "preview_compose"):
            try:
                w = getattr(self, name, None)
                if w is not None:
                    w.setMaximumHeight(16777215)
                    w.setMinimumHeight(100)
                    w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            except Exception:
                pass


    def _adapt_layout_to_size(self):
        """Ajusta dígitos e controles à largura real do painel (responsivo).

        v1.3.1: os dígitos e os controles são dimensionados pela largura do
        painel de controles (viewport do scroll), não pela janela inteira —
        numa janela de 50% da tela os dígitos antigos (96 px) não cabiam no
        painel de ~340 px e cortavam. Em janelas estreitas os spins/combos
        também encolhem (modo compacto) e o rótulo da timeline pode quebrar
        linha, para nenhuma fileira estourar o painel.
        """
        try:
            avail = 0
            try:
                sp = getattr(self, "_splitter", None)
                if sp is not None and sp.widget(0) is not None:
                    left_w = sp.widget(0)
                    if isinstance(left_w, QScrollArea):
                        avail = left_w.viewport().width()
                    else:
                        avail = left_w.width()
            except Exception:
                avail = 0
            if avail <= 0:
                avail = max(280, self.width() // 2)
            # largura útil para a fileira de dígitos (margens + segurança)
            budget = max(200, avail - 12)
            # fileira: 4 dígitos + ":" + "h" (reserva) + espaçamentos
            dw = int((budget - 15) / 4.67)
            dw = max(52, min(104, dw))
            dh = int(dw * 1.15)
            fs = int(dw * 0.74)
            sep_w = max(12, dw // 3)
            for dig in (
                getattr(self, "dig_min_dez", None),
                getattr(self, "dig_min_uni", None),
                getattr(self, "dig_seg_dez", None),
                getattr(self, "dig_seg_uni", None),
            ):
                if dig is None:
                    continue
                try:
                    dig.applySize(dw, dh, fs)
                except Exception:
                    dig.setFixedSize(dw, dh)
            try:
                sep = getattr(self, "_sep_colon", None)
                if sep is not None:
                    sep.setFixedSize(sep_w, dh)
                    col = getattr(self, "color_crono", "#00FFCC") or "#00FFCC"
                    sep.setStyleSheet(
                        f"color:{col}; font: bold {max(24, int(fs * 0.9))}px Consolas;"
                    )
                if hasattr(self, "lbl_hour_h") and self.lbl_hour_h is not None:
                    self.lbl_hour_h.setFixedSize(sep_w, dh)
            except Exception:
                pass
            # dígitos da captura (Monitor B): v1.7.2 MESMO
            # tamanho do principal (dw/dh/fs idênticos), linha
            # própria centrada como a do Monitor A
            try:
                dwc, dhc, fsc = dw, dh, fs
                for dig in (
                    getattr(self, "dig_cap_min_dez", None),
                    getattr(self, "dig_cap_min_uni", None),
                    getattr(self, "dig_cap_seg_dez", None),
                    getattr(self, "dig_cap_seg_uni", None),
                ):
                    if dig is None:
                        continue
                    try:
                        dig.applySize(dwc, dhc, fsc)
                    except Exception:
                        dig.setFixedSize(dwc, dhc)
                sep_cap = getattr(self, "_sep_cap_colon", None)
                if sep_cap is not None:
                    sep_cap.setFixedSize(sep_w, dhc)
                    col_cap = getattr(
                        self, "color_crono_cap", "#00FFCC") or "#00FFCC"
                    sep_cap.setStyleSheet(
                        f"color:{col_cap}; font: bold "
                        f"{max(24, int(fsc * 0.9))}px Consolas;")
            except Exception:
                pass
            # modo compacto: spins/combos mais estreitos + rótulo da timeline
            # pode quebrar linha, para nenhuma fileira estourar o painel.
            try:
                compact = avail < 420
                host = None
                sp = getattr(self, "_splitter", None)
                if sp is not None and isinstance(sp.widget(0), QScrollArea):
                    host = sp.widget(0).widget()
                if host is not None:
                    if compact:
                        for spin in host.findChildren(QSpinBox):
                            spin.setFixedWidth(64)
                        for cb in host.findChildren(QComboBox):
                            cb.setMinimumWidth(64)
                    else:
                        # v1.3.2: restaura a largura polida (78/88 px conforme o
                        # sufixo). NUNCA restaurar spin.width(): antes do layout
                        # ele vale 640 px, e o spin ficava com 640 px de largura
                        # — o conteúdo do painel ia para 1377 px e os monitores
                        # cortavam os controles no Mac em tela cheia.
                        self._polish_spinboxes(host)
                        for cb in host.findChildren(QComboBox):
                            cb.setMinimumWidth(120)
            except Exception:
                pass
        except Exception:
            pass

    def _settings_path(self):
        """settings.json: preferências do app (janela, idioma, preenchimento)."""
        try:
            d = _app_data_dir()
            d.mkdir(parents=True, exist_ok=True)
            return d / "settings.json"
        except Exception:
            return Path("settings.json")

    def _save_settings(self, quiet=True):
        """Salva geometria da janela e preferências do app em JSON."""
        try:
            import json
            try:
                geo = self.geometry()
                maximized = bool(self.isMaximized())
            except Exception:
                geo, maximized = None, True
            data = {
                "version": APP_VERSION,
                "saved_at": datetime.now().isoformat(timespec="seconds"),
                "maximized": maximized,
                "geometry": [int(geo.x()), int(geo.y()), int(geo.width()), int(geo.height())] if geo is not None else None,
                "ui_lang": str(getattr(self, "ui_lang", "pt") or "pt"),
                "output_fill_mode": str(getattr(self, "output_fill_mode", "fit") or "fit"),
                "gpu_monitor_b": bool(getattr(
                    self, "_gpu_user_enabled", False)),
            }
            self._settings_path().write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            return True
        except Exception as e:
            try:
                log_error("settings save", e)
            except Exception:
                pass
            return False

    def _load_settings(self):
        """Restaura geometria/idioma/modo de preenchimento salvos (se válidos).
        A geometria é limitada à área visível do monitor principal, para não
        abrir fora da tela se o monitor mudou."""
        self._restored_maximized = True
        try:
            import json
            path = self._settings_path()
            if not path.is_file():
                return False
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return False
            # v1.3.1: o padrão é abrir maximizado (tela cheia) em todas as
            # plataformas, inclusive no Mac — a janela de 50% da v1.2.0
            # parecia minimizada e os painéis cortavam.
            maximized = data.get("maximized", True)
            # v1.3.1: no macOS, quem vem de versão anterior a 1.3.1 abre
            # maximizado (tela cheia) uma vez e ignora a geometria antiga
            # (que era a que cortava os painéis); depois o app respeita a
            # escolha do usuário normalmente.
            skip_geo = False
            if sys.platform == "darwin":
                try:
                    if str(data.get("version") or "") < "1.3.8":
                        maximized = True
                        skip_geo = True
                except Exception:
                    pass
            self._restored_maximized = bool(maximized)
            geo = data.get("geometry")
            if (not maximized) and isinstance(geo, (list, tuple)) and len(geo) == 4 and not skip_geo:
                try:
                    x, y, w, h = (int(v) for v in geo)
                    w = max(640 if sys.platform == "darwin" else 800, min(w, 3840))
                    h = max(480 if sys.platform == "darwin" else 600, min(h, 2160))
                    try:
                        avail = QGuiApplication.primaryScreen().availableGeometry()
                        # v1.2.0: a janela restaurada nunca pode ser maior que
                        # a área visível (evita painéis cortados ao trocar de
                        # monitor, ex.: geometria salva no Windows e aberta
                        # num Mac menor).
                        w = min(w, max(640 if sys.platform == "darwin" else 800, avail.width() - 40))
                        h = min(h, max(480 if sys.platform == "darwin" else 600, avail.height() - 40))
                        x = max(avail.x() - w + 80, min(x, avail.x() + avail.width() - 80))
                        y = max(avail.y(), min(y, avail.y() + avail.height() - 80))
                    except Exception:
                        pass
                    self.setGeometry(x, y, w, h)
                except Exception:
                    pass
            lang = str(data.get("ui_lang") or "").strip()
            if lang in LANG_PACKS:
                self.ui_lang = lang
            mode = str(data.get("output_fill_mode") or "").strip()
            if mode in ("fit", "fill", "stretch"):
                self.output_fill_mode = mode
            # v1.8.0 motor GPU: preferência salva (env manda mais).
            # v1.8.1: no Mac, settings de versão <1.8.1 gravou
            # gpu_monitor_b=false pelo PADRÃO antigo (GPU só
            # Windows), não por escolha — ignora esse false uma
            # vez p/ o Mac nascer com GPU; desligar depois grava
            # com versão nova e passa a valer.
            _gpu_saved = data.get("gpu_monitor_b")
            if sys.platform == "darwin" and _gpu_saved is False:
                try:
                    _v = tuple(int(x) for x in str(
                        data.get("version") or "0").split(".")[:3])
                except Exception:
                    _v = (0,)
                if _v < (1, 8, 1):
                    _gpu_saved = True  # nasce com GPU (novo padrão)
            if _gpu_env_override() is None \
                    and isinstance(_gpu_saved, bool):
                self._gpu_user_enabled = bool(
                    _gpu_saved and GPU_WIDGET_OK)
                chk = getattr(self, "chk_gpu_b", None)
                if chk is not None:
                    chk.blockSignals(True)
                    chk.setChecked(self._gpu_user_enabled)
                    chk.blockSignals(False)
            return True
        except Exception as e:
            try:
                log_error("settings load", e)
            except Exception:
                pass
            return False

    def _scene_backup_path(self):
        d = _app_data_dir()
        try:
            d.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        return d / "last_scene_backup.json"

    def _collect_scene_state(self):
        """Snapshot da cena atual (cronômetro, textos, posições, mídias, fila)."""
        def _path(p):
            try:
                return str(p) if p else ""
            except Exception:
                return ""

        state = {
            "version": 1,
            "saved_at": datetime.now().isoformat(timespec="seconds"),
            "total_seconds": int(getattr(self, "total_seconds", 0) or 0),
            "count_down": bool(getattr(self, "count_down", False)),
            "show_crono": bool(getattr(self, "show_crono", True)),
            "show_clock": bool(getattr(self, "show_clock", True)),
            "color_crono": str(getattr(self, "color_crono", "#00FFCC")),
            "color_clock": str(getattr(self, "color_clock", "#FFFFFF")),
            "font_crono": int(getattr(self, "font_crono", 380) or 380),
            "font_clock": int(getattr(self, "font_clock", 80) or 80),
            "pos_crono": list(getattr(self, "pos_crono", (0.5, 0.48))),
            "pos_clock": list(getattr(self, "pos_clock", (0.5, 0.72))),
            "aviso_active": bool(getattr(self, "aviso_active", False)),
            "aviso_text": str(getattr(self, "aviso_text", "") or ""),
            "aviso_font": int(getattr(self, "aviso_font", 120) or 120),
            "aviso_color": str(getattr(self, "aviso_color", "#FFEE88")),
            "pos_aviso": list(getattr(self, "pos_aviso", (0.5, 0.88))),
            "aviso_lang": str(getattr(self, "aviso_lang", "pt") or "pt"),
            "ui_lang": str(getattr(self, "ui_lang", "pt") or "pt"),
            "footer_cap_active": bool(getattr(self, "footer_cap_active", False)),
            "footer_cap_text": str(getattr(self, "footer_cap_text", "") or ""),
            "footer_cap_font": int(getattr(self, "footer_cap_font", 42) or 42),
            "footer_cap_color": str(getattr(self, "footer_cap_color", "#FFFFFF")),
            "pos_footer_cap": list(getattr(self, "pos_footer_cap", (0.5, 0.94))),
            "footer_cap_lang": str(getattr(self, "footer_cap_lang", "pt") or "pt"),
            "output_fill_mode": str(getattr(self, "output_fill_mode", "fit") or "fit"),
            "cap_fill_mode": str(getattr(self, "cap_fill_mode", "fill") or "fill"),
            "cap_volume": int(getattr(self, "cap_volume", 80) or 80),
            "weekday_color": str(getattr(self, "weekday_color", "#FFCC66")),
            "weekday_date_color": str(getattr(
                self, "weekday_date_color", "#FFCC66")),
            "weekday_time_color": str(getattr(
                self, "weekday_time_color", "#FFCC66")),
            "weekday_font_size": int(getattr(self, "weekday_font_size", 120) or 120),
            "weekday_font_family": str(getattr(self, "weekday_font_family", "Segoe UI")),
            "pos_weekday": list(getattr(self, "pos_weekday", (0.5, 0.42))),
            "pos_weekday_date": list(getattr(self, "pos_weekday_date", (0.5, 0.58))),
            "pos_weekday_time": list(getattr(self, "pos_weekday_time", (0.5, 0.72))),
            "weekday_show_name": bool(getattr(self, "weekday_show_name", True)),
            "weekday_show_date": bool(getattr(self, "weekday_show_date", False)),
            "weekday_show_time": bool(getattr(self, "weekday_show_time", False)),
            "weekday_date_size": int(getattr(self, "weekday_date_size", 56) or 56),
            "weekday_time_size": int(getattr(self, "weekday_time_size", 64) or 64),
            "weekday_text_active": bool(getattr(self, "weekday_text_active", False)),
            "weekday_text_content": str(getattr(self, "weekday_text_content", "") or ""),
            "weekday_text_font": int(getattr(self, "weekday_text_font", 48) or 48),
            "weekday_text_color": str(getattr(self, "weekday_text_color", "#FFEE88")),
            "pos_weekday_text": list(getattr(self, "pos_weekday_text", (0.5, 0.88))),
            "weekday_text_family": str(getattr(self, "weekday_text_family", "Segoe UI")),
            "weekday_text_bold": bool(getattr(self, "weekday_text_bold", True)),
            "weekday_text_italic": bool(getattr(self, "weekday_text_italic", False)),
            "weekday_text_underline": bool(getattr(self, "weekday_text_underline", False)),
            "weekday_text_align": str(getattr(self, "weekday_text_align", "center") or "center"),
            "cap_muted": bool(getattr(self, "cap_muted", False)),
            "bg_color_a": str(getattr(self, "bg_color_a", "#000000") or "#000000"),
            "bg_color_a_bottom": str(getattr(self, "bg_color_a_bottom", "#111111") or "#111111"),
            "bg_dual_a": bool(getattr(self, "bg_dual_a", False)),
            "bg_split_a": float(getattr(self, "bg_split_a", 0.72) or 0.72),
            "bg_color_c": str(getattr(self, "bg_color_c", "#000000") or "#000000"),
            "bg_color_c_bottom": str(getattr(self, "bg_color_c_bottom", "#111111") or "#111111"),
            "bg_split_c": float(getattr(self, "bg_split_c", 0.72) or 0.72),
            "bg_dual_c": bool(getattr(self, "bg_dual_c", False)),
            "bg_image_c_path": _path(getattr(self, "bg_image_c_path", None)),
            # v1.7.0: fundo animado do Monitor C
            "bg_c_anim_on": bool(getattr(self, "bg_c_anim_on", False)),
            "bg_c_anim_kind": str(getattr(
                self, "bg_c_anim_kind", BG_C_PATTERNS[0][0])),
            "bg_c_anim_intensity": int(getattr(
                self, "bg_c_anim_intensity", 55) or 55),
            "bg_c_anim_speed": int(getattr(
                self, "bg_c_anim_speed", 160) or 160),
        }
        try:
            cap = getattr(self, "capture", None)
            if cap is not None:
                state["bg_path"] = _path(getattr(cap, "bg_path", None))
                state["bg_kind"] = str(getattr(cap, "bg_kind", "") or "")
                state["bg_scale"] = float(getattr(cap, "bg_scale", 1.0) or 1.0)
                state["bg_pos"] = list(getattr(cap, "bg_pos", (0.5, 0.5)))
                state["vid_queue"] = [_path(p) for p in list(getattr(cap, "vid_queue", []) or [])]
                state["vid_queue_index"] = int(getattr(cap, "vid_queue_index", 0) or 0)
                state["vid_queue_mode"] = str(getattr(cap, "vid_queue_mode", "one") or "one")
                state["vid2_path"] = _path(getattr(cap, "vid2_path", None))
                state["vid2_scale"] = float(getattr(cap, "vid2_scale", 0.4) or 0.4)
                state["vid2_pos"] = list(getattr(cap, "vid2_pos", (0.75, 0.75)))
                state["slide_paths"] = [_path(p) for p in list(getattr(cap, "slide_paths", []) or [])]
                state["media_scale"] = float(getattr(cap, "media_scale", 0.42) or 0.42)
                state["media_pos"] = list(getattr(cap, "media_pos", (0.5, 0.5)))
                state["cam_shape"] = str(getattr(cap, "cam_shape", "full") or "full")
                state["bg_shape"] = str(getattr(cap, "bg_shape", "full") or "full")
                state["vid2_shape"] = str(getattr(cap, "vid2_shape", "full") or "full")
                state["overlay_crono"] = bool(getattr(cap, "overlay_crono", True))
                state["overlay_clock"] = bool(getattr(cap, "overlay_clock", False))
                # v1.7.0: mosaico — filas, ordem, ligadas, fotos
                state["mosaic_on"] = bool(getattr(cap, "mosaic_on", False))
                state["mosaic_queues"] = [
                    [_path(x) for x in list(q or [])]
                    for q in (getattr(cap, "mosaic_queues", [[], []])
                              or [[], []])]
                state["mosaic_queue_index"] = list(
                    getattr(cap, "mosaic_queue_index", [0, 0]) or [0, 0])
                state["mosaic_queue_modes"] = list(
                    getattr(cap, "mosaic_queue_modes",
                            ["one", "one"]) or ["one", "one"])
                state["mosaic_order"] = list(
                    getattr(cap, "mosaic_order", [0, 1, 2]) or [0, 1, 2])
                state["mosaic_visible"] = list(
                    getattr(cap, "mosaic_visible",
                            [True, True, True]) or [True, True, True])
                state["mosaic_panel_paths"] = [
                    _path(x) for x in list(
                        getattr(cap, "mosaic_panel_paths", []) or [])]
                state["mosaic_panel_index"] = int(
                    getattr(cap, "mosaic_panel_index", 0) or 0)
                state["mosaic_panel_interval"] = int(
                    getattr(cap, "mosaic_panel_interval", 5) or 5)
                state["mosaic_panel_text"] = str(
                    getattr(cap, "mosaic_panel_text", "") or "")
        except Exception:
            pass
        try:
            # proporções dos splitters
            if hasattr(self, "_splitter") and self._splitter is not None:
                state["splitter_sizes"] = list(self._splitter.sizes())
            if hasattr(self, "_pvw_top_split") and self._pvw_top_split is not None:
                state["pvw_top_sizes"] = list(self._pvw_top_split.sizes())
            if hasattr(self, "_pvw_split") and self._pvw_split is not None:
                state["pvw_sizes"] = list(self._pvw_split.sizes())
        except Exception:
            pass
        return state

    def _save_scene_backup(self, quiet=True):
        """Salva backup da última cena (para fechar de repente ou restaurar)."""
        try:
            import json
            path = self._scene_backup_path()
            state = self._collect_scene_state()
            path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            if not quiet:
                try:
                    self._set_pvw_status("Backup da cena salvo")
                except Exception:
                    pass
            return True
        except Exception as e:
            print("[scene backup]", e)
            try:
                log_error("scene backup", e)
            except Exception:
                pass
            return False

    def _restore_scene_backup(self):
        """Restaura a última cena salva (se existir)."""
        try:
            import json
            path = self._scene_backup_path()
            if not path.is_file():
                return False
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return False

            def _tup(v, default):
                try:
                    if isinstance(v, (list, tuple)) and len(v) >= 2:
                        return (float(v[0]), float(v[1]))
                except Exception:
                    pass
                return default

            self.total_seconds = int(data.get("total_seconds", 0) or 0)
            self.count_down = bool(data.get("count_down", False))
            self.show_crono = bool(data.get("show_crono", True))
            self.show_clock = bool(data.get("show_clock", True))
            self.color_crono = str(data.get("color_crono", self.color_crono))
            self.color_clock = str(data.get("color_clock", self.color_clock))
            self.font_crono = int(data.get("font_crono", self.font_crono) or self.font_crono)
            self.font_clock = int(data.get("font_clock", self.font_clock) or self.font_clock)
            self.pos_crono = _tup(data.get("pos_crono"), self.pos_crono)
            self.pos_clock = _tup(data.get("pos_clock"), self.pos_clock)
            self.aviso_text = str(data.get("aviso_text", "") or "")
            self.aviso_font = int(data.get("aviso_font", self.aviso_font) or self.aviso_font)
            self.aviso_color = str(data.get("aviso_color", self.aviso_color))
            self.pos_aviso = _tup(data.get("pos_aviso"), self.pos_aviso)
            self.aviso_lang = str(data.get("aviso_lang", "pt") or "pt")
            if data.get("aviso_active"):
                try:
                    self._set_aviso_active(True)
                except Exception:
                    self.aviso_active = True
            self.footer_cap_text = str(data.get("footer_cap_text", "") or "")
            self.footer_cap_font = int(data.get("footer_cap_font", self.footer_cap_font) or self.footer_cap_font)
            self.footer_cap_color = str(data.get("footer_cap_color", self.footer_cap_color))
            self.pos_footer_cap = _tup(data.get("pos_footer_cap"), self.pos_footer_cap)
            self.footer_cap_lang = str(data.get("footer_cap_lang", "pt") or "pt")
            self.footer_cap_active = bool(data.get("footer_cap_active", False))
            self.output_fill_mode = str(data.get("output_fill_mode", "fit") or "fit")
            self.cap_fill_mode = str(data.get("cap_fill_mode", "fill") or "fill")
            self.cap_volume = int(data.get("cap_volume", 80) or 80)
            self.weekday_color = str(data.get("weekday_color", self.weekday_color))
            self.weekday_date_color = str(data.get(
                "weekday_date_color",
                getattr(self, "weekday_date_color", self.weekday_color)))
            self.weekday_time_color = str(data.get(
                "weekday_time_color",
                getattr(self, "weekday_time_color", self.weekday_color)))
            for _part, _val in (("day", self.weekday_color),
                                ("date", self.weekday_date_color),
                                ("time", self.weekday_time_color)):
                try:
                    self._set_weekday_part_color(_part, _val)
                except Exception:
                    pass
            self.weekday_font_size = int(data.get("weekday_font_size", self.weekday_font_size) or self.weekday_font_size)
            self.pos_weekday = _tup(data.get("pos_weekday"), self.pos_weekday)
            self.pos_weekday_date = _tup(data.get("pos_weekday_date"), getattr(self, "pos_weekday_date", (0.5, 0.58)))
            self.pos_weekday_time = _tup(data.get("pos_weekday_time"), getattr(self, "pos_weekday_time", (0.5, 0.72)))
            self.weekday_show_name = bool(data.get("weekday_show_name", True))
            self.weekday_show_date = bool(data.get("weekday_show_date", False))
            self.weekday_show_time = bool(data.get("weekday_show_time", False))
            self.weekday_date_size = int(data.get("weekday_date_size", getattr(self, "weekday_date_size", 56)) or 56)
            self.weekday_time_size = int(data.get("weekday_time_size", getattr(self, "weekday_time_size", 64)) or 64)
            self.weekday_text_active = bool(data.get("weekday_text_active", False))
            self.weekday_text_content = str(data.get("weekday_text_content", "") or "")
            self.weekday_text_font = int(data.get("weekday_text_font", getattr(self, "weekday_text_font", 48)) or 48)
            self.weekday_text_color = str(data.get("weekday_text_color", getattr(self, "weekday_text_color", "#FFEE88")))
            self.pos_weekday_text = _tup(data.get("pos_weekday_text"), getattr(self, "pos_weekday_text", (0.5, 0.88)))
            self.weekday_text_family = str(data.get("weekday_text_family", getattr(self, "weekday_text_family", "Segoe UI")))
            self.weekday_text_bold = bool(data.get("weekday_text_bold", True))
            self.weekday_text_italic = bool(data.get("weekday_text_italic", False))
            self.weekday_text_underline = bool(data.get("weekday_text_underline", False))
            self.weekday_text_align = str(data.get("weekday_text_align", "center") or "center")
            self.cap_muted = bool(data.get("cap_muted", False))
            self.bg_color_a = str(data.get("bg_color_a", getattr(self, "bg_color_a", "#000000")) or "#000000")
            self.bg_color_a_bottom = str(data.get("bg_color_a_bottom", getattr(self, "bg_color_a_bottom", "#111111")) or "#111111")
            self.bg_dual_a = bool(data.get("bg_dual_a", False))
            try:
                self.bg_split_a = max(0.30, min(0.90, float(data.get("bg_split_a", 0.72) or 0.72)))
            except Exception:
                self.bg_split_a = 0.72
            self.bg_color_c = str(data.get("bg_color_c", getattr(self, "bg_color_c", "#000000")) or "#000000")

            try:
                self.bg_color_c_bottom = str(data.get("bg_color_c_bottom", getattr(self, "bg_color_c_bottom", "#111111")) or "#111111")
                self.bg_split_c = float(data.get("bg_split_c", getattr(self, "bg_split_c", 0.72)) or 0.72)
                self.bg_dual_c = bool(data.get("bg_dual_c", False))
                if hasattr(self, "chk_bg_dual_c"):
                    self.chk_bg_dual_c.blockSignals(True)
                    self.chk_bg_dual_c.setChecked(self.bg_dual_c)
                    self.chk_bg_dual_c.blockSignals(False)
                if hasattr(self, "spin_bg_split_c"):
                    self.spin_bg_split_c.blockSignals(True)
                    self.spin_bg_split_c.setValue(int(round(self.bg_split_c * 100)))
                    self.spin_bg_split_c.blockSignals(False)
                if hasattr(self, "btn_bg_color_c2"):
                    self.btn_bg_color_c2.setStyleSheet(
                        f"background:{self.bg_color_c_bottom}; color:#fff; font-weight:800; padding:4px 8px;"
                    )
            except Exception:
                pass
            try:
                if hasattr(self, "btn_bg_color_a"):
                    self.btn_bg_color_a.setStyleSheet(
                        f"background:{self.bg_color_a}; color:#fff; font-weight:800; padding:4px 10px;"
                    )
                if hasattr(self, "btn_bg_color_a2"):
                    self.btn_bg_color_a2.setStyleSheet(
                        f"background:{self.bg_color_a_bottom}; color:#fff; font-weight:800; padding:4px 10px;"
                    )
                if hasattr(self, "chk_bg_dual_a"):
                    self.chk_bg_dual_a.blockSignals(True)
                    self.chk_bg_dual_a.setChecked(self.bg_dual_a)
                    self.chk_bg_dual_a.blockSignals(False)
                if hasattr(self, "spin_bg_split_a"):
                    self.spin_bg_split_a.blockSignals(True)
                    self.spin_bg_split_a.setValue(int(round(self.bg_split_a * 100)))
                    self.spin_bg_split_a.blockSignals(False)
                if hasattr(self, "btn_bg_color_c"):
                    self.btn_bg_color_c.setStyleSheet(
                        f"background:{self.bg_color_c}; color:#fff; font-weight:800; padding:4px 8px;"
                    )
            except Exception:
                pass
            # sincroniza checkboxes / spins do dia da semana
            try:
                if hasattr(self, "chk_weekday_name"):
                    self.chk_weekday_name.blockSignals(True)
                    self.chk_weekday_name.setChecked(self.weekday_show_name)
                    self.chk_weekday_name.blockSignals(False)
                if hasattr(self, "chk_weekday_date"):
                    self.chk_weekday_date.blockSignals(True)
                    self.chk_weekday_date.setChecked(self.weekday_show_date)
                    self.chk_weekday_date.blockSignals(False)
                if hasattr(self, "chk_weekday_time"):
                    self.chk_weekday_time.blockSignals(True)
                    self.chk_weekday_time.setChecked(self.weekday_show_time)
                    self.chk_weekday_time.blockSignals(False)
                if hasattr(self, "spin_weekday_date_size"):
                    self.spin_weekday_date_size.blockSignals(True)
                    self.spin_weekday_date_size.setValue(self.weekday_date_size)
                    self.spin_weekday_date_size.blockSignals(False)
                if hasattr(self, "spin_weekday_time_size"):
                    self.spin_weekday_time_size.blockSignals(True)
                    self.spin_weekday_time_size.setValue(self.weekday_time_size)
                    self.spin_weekday_time_size.blockSignals(False)
                if hasattr(self, "btn_cap_mute"):
                    self.btn_cap_mute.blockSignals(True)
                    self.btn_cap_mute.setChecked(self.cap_muted)
                    self.btn_cap_mute.setText("🔇" if self.cap_muted else "🔊")
                    self.btn_cap_mute.blockSignals(False)
                if hasattr(self, "chk_weekday_text"):
                    self.chk_weekday_text.blockSignals(True)
                    self.chk_weekday_text.setChecked(self.weekday_text_active)
                    self.chk_weekday_text.blockSignals(False)
                if hasattr(self, "edit_weekday_text"):
                    self.edit_weekday_text.blockSignals(True)
                    self.edit_weekday_text.setPlainText(self.weekday_text_content)
                    self.edit_weekday_text.blockSignals(False)
                if hasattr(self, "spin_weekday_text_font"):
                    self.spin_weekday_text_font.blockSignals(True)
                    self.spin_weekday_text_font.setValue(self.weekday_text_font)
                    self.spin_weekday_text_font.blockSignals(False)
            except Exception:
                pass

            # UI text boxes
            try:
                if hasattr(self, "edit_aviso") and self.edit_aviso is not None:
                    self.edit_aviso.blockSignals(True)
                    self.edit_aviso.setPlainText(self.aviso_text)
                    self.edit_aviso.blockSignals(False)
            except Exception:
                pass
            try:
                if hasattr(self, "edit_footer_cap") and self.edit_footer_cap is not None:
                    self.edit_footer_cap.blockSignals(True)
                    self.edit_footer_cap.setPlainText(self.footer_cap_text)
                    self.edit_footer_cap.blockSignals(False)
            except Exception:
                pass
            try:
                self.atualizar_texto_cronometro()
            except Exception:
                pass

            # captura / fila — caminhos + parâmetros de layout
            try:
                cap = getattr(self, "capture", None)
                if cap is not None:
                    q = [p for p in list(data.get("vid_queue") or []) if p and Path(p).is_file()]
                    cap.vid_queue = q
                    cap.vid_queue_index = max(0, min(len(q) - 1, int(data.get("vid_queue_index", 0) or 0))) if q else 0
                    cap.vid_queue_mode = str(data.get("vid_queue_mode", "one") or "one")
                    bg = data.get("bg_path") or ""
                    if bg and Path(bg).is_file():
                        cap.bg_path = bg
                        cap.bg_kind = str(data.get("bg_kind", "video") or "video")
                    try:
                        cap.bg_scale = float(data.get("bg_scale", getattr(cap, "bg_scale", 1.0)) or 1.0)
                        bp = data.get("bg_pos")
                        if isinstance(bp, (list, tuple)) and len(bp) >= 2:
                            cap.bg_pos = (float(bp[0]), float(bp[1]))
                    except Exception:
                        pass
                    try:
                        cap.vid2_scale = float(data.get("vid2_scale", getattr(cap, "vid2_scale", 0.4)) or 0.4)
                        vp = data.get("vid2_pos")
                        if isinstance(vp, (list, tuple)) and len(vp) >= 2:
                            cap.vid2_pos = (float(vp[0]), float(vp[1]))
                    except Exception:
                        pass
                    try:
                        slides = [p for p in list(data.get("slide_paths") or []) if p and Path(p).is_file()]
                        if slides:
                            cap.slide_paths = slides
                    except Exception:
                        pass
                    try:
                        cap.media_scale = float(data.get("media_scale", getattr(cap, "media_scale", 0.42)) or 0.42)
                        mp = data.get("media_pos")
                        if isinstance(mp, (list, tuple)) and len(mp) >= 2:
                            cap.media_pos = (float(mp[0]), float(mp[1]))
                        cap.cam_shape = str(data.get("cam_shape", getattr(cap, "cam_shape", "full")) or "full")
                        cap.bg_shape = "full"
                        cap.vid2_shape = str(data.get("vid2_shape", getattr(cap, "vid2_shape", "full")) or "full")
                        try:
                            if hasattr(self, "combo_vid2_shape"):
                                for i in range(self.combo_vid2_shape.count()):
                                    if self.combo_vid2_shape.itemData(i) == cap.vid2_shape:
                                        self.combo_vid2_shape.blockSignals(True)
                                        self.combo_vid2_shape.setCurrentIndex(i)
                                        self.combo_vid2_shape.blockSignals(False)
                                        break
                        except Exception:
                            pass
                        cap.overlay_crono = bool(data.get("overlay_crono", True))
                        cap.overlay_clock = bool(data.get("overlay_clock", False))
                    except Exception:
                        pass
            except Exception:
                pass
            # imagem de fundo do Painel C
            try:
                p_c = data.get("bg_image_c_path") or ""
                if p_c and Path(p_c).is_file():
                    img = QImage(p_c)
                    if not img.isNull():
                        if max(img.width(), img.height()) > 1920:
                            img = img.scaled(1920, 1080, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                        self.bg_image_c = img
                        self.bg_image_c_path = p_c
            except Exception:
                pass
            # v1.7.0: fundo animado do C + mosaico (filas/ordem/
            # ligadas/fotos) — validados, sem travar a abertura
            try:
                _kind = str(data.get("bg_c_anim_kind") or "")
                if _kind in dict(BG_C_PATTERNS):
                    self.bg_c_anim_kind = _kind
                    if hasattr(self, "combo_bg_c_anim"):
                        for _j in range(self.combo_bg_c_anim.count()):
                            if self.combo_bg_c_anim.itemData(_j) == _kind:
                                self.combo_bg_c_anim.blockSignals(True)
                                self.combo_bg_c_anim.setCurrentIndex(_j)
                                self.combo_bg_c_anim.blockSignals(False)
                                break
                self.bg_c_anim_intensity = max(10, min(100, int(
                    data.get("bg_c_anim_intensity", 55) or 55)))
                if hasattr(self, "slider_bg_c_anim"):
                    self.slider_bg_c_anim.blockSignals(True)
                    self.slider_bg_c_anim.setValue(
                        self.bg_c_anim_intensity)
                    self.slider_bg_c_anim.blockSignals(False)
                    self.lbl_bg_c_anim.setText(
                        f"{self.bg_c_anim_intensity}%")
                self.bg_c_anim_speed = max(50, min(300, int(
                    data.get("bg_c_anim_speed", 160) or 160)))
                if hasattr(self, "slider_bg_c_anim_speed"):
                    self.slider_bg_c_anim_speed.blockSignals(True)
                    self.slider_bg_c_anim_speed.setValue(
                        self.bg_c_anim_speed)
                    self.slider_bg_c_anim_speed.blockSignals(False)
                    self.lbl_bg_c_anim_speed.setText(
                        f"{self.bg_c_anim_speed}%")
                if bool(data.get("bg_c_anim_on")):
                    if hasattr(self, "chk_bg_c_anim"):
                        self.chk_bg_c_anim.setChecked(True)
                    else:
                        self._bg_c_anim_set_on(True)
            except Exception:
                pass
            try:
                _cap = self.capture
                _qs = data.get("mosaic_queues")
                if isinstance(_qs, list):
                    _cap.mosaic_queues = [
                        [str(x) for x in list(q or [])
                         if x and Path(str(x)).is_file()]
                        for q in (_qs + [[], []])[:2]]
                _cap.mosaic_queue_index = list(
                    data.get("mosaic_queue_index") or [0, 0])
                _cap.mosaic_queue_modes = list(
                    data.get("mosaic_queue_modes") or ["one", "one"])
                if data.get("mosaic_order") is not None:
                    _cap.mosaic_order = list(data.get("mosaic_order"))
                if data.get("mosaic_visible") is not None:
                    _cap.mosaic_visible = list(
                        data.get("mosaic_visible"))
                _pp = [str(x) for x in list(
                    data.get("mosaic_panel_paths") or [])
                    if x and Path(str(x)).is_file()]
                if _pp:
                    _cap.mosaic_panel_paths = _pp
                    _cap.mosaic_panel_index = max(0, min(
                        len(_pp) - 1,
                        int(data.get("mosaic_panel_index", 0) or 0)))
                _cap.mosaic_panel_interval = max(1, min(10, int(
                    data.get("mosaic_panel_interval", 5) or 5)))
                if data.get("mosaic_panel_text") is not None:
                    _cap.mosaic_panel_text = str(
                        data.get("mosaic_panel_text") or "")
                self._mosaic_normalize_state()
                # carrega o item atual de cada fila (escalonado,
                # mutado) e a foto atual, sem bloquear a abertura
                for _i in range(MOSAIC_LANES):
                    _q = _cap.mosaic_queues[_i]
                    if _q:
                        _idx = _cap.mosaic_queue_index[_i]
                        QTimer.singleShot(
                            300 + _i * 300,
                            lambda idx=_i, pth=_q[_idx]:
                                self._mosaic_load(idx, pth, play=False))
                if _cap.mosaic_panel_paths:
                    QTimer.singleShot(
                        900, lambda: self._mosaic_panel_load(
                            _cap.mosaic_panel_paths[
                                _cap.mosaic_panel_index],
                            from_sequence=True))
                QTimer.singleShot(1000, self._mosaic_apply_layout)
                if bool(data.get("mosaic_on")) and hasattr(
                        self, "chk_mosaic"):
                    QTimer.singleShot(
                        1100, lambda: self.chk_mosaic.setChecked(True))
            except Exception:
                pass

            try:
                self._update_vidq_total_label()
            except Exception:
                pass
            # recarrega mídias de forma assíncrona (não trava a UI)
            try:
                QTimer.singleShot(120, lambda: self._reload_media_from_state(data))
            except Exception:
                try:
                    self._reload_media_from_state(data)
                except Exception:
                    pass
            try:
                self.refresh_outputs()
                self.preview.update()
                self.preview_capture.update()
                if hasattr(self, "preview_compose"):
                    self.preview_compose.update()
            except Exception:
                pass
            try:
                self._set_pvw_status("Cena restaurada do backup")
            except Exception:
                pass
            return True
        except Exception as e:
            print("[scene restore]", e)
            return False

    def _reload_media_from_state(self, data):
        """Recarrega arquivos de mídia salvos no setup (leve, em passos)."""
        if not isinstance(data, dict):
            return
        try:
            bg = data.get("bg_path") or ""
            kind = str(data.get("bg_kind", "") or "")
            if bg and Path(bg).is_file():
                low = Path(bg).suffix.lower()
                if kind == "image" or low in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"):
                    try:
                        pix = QPixmap(bg)
                        if not pix.isNull():
                            try:
                                pix = self._limit_pixmap(pix, 1920)
                            except Exception:
                                pass
                            self.capture.image = pix
                            self.capture.show_image = True
                            self.capture.bg_kind = "image"
                            self.capture.bg_path = bg
                    except Exception:
                        pass
                elif kind == "gif" or low == ".gif":
                    try:
                        self.capture.bg_path = bg
                        self.capture.bg_kind = "gif"
                        # reutiliza loader de GIF se existir
                        if hasattr(self, "_load_cap_gif"):
                            self._load_cap_gif(bg)
                    except Exception:
                        pass
                else:
                    # vídeo — não bloqueia: agenda play depois
                    try:
                        self.capture.bg_path = bg
                        self.capture.bg_kind = "video"
                        QTimer.singleShot(50, lambda p=bg: self._open_bg_video_soft(p))
                    except Exception:
                        pass
            vid2 = data.get("vid2_path") or ""
            if vid2 and Path(vid2).is_file():
                try:
                    QTimer.singleShot(180, lambda p=vid2: self._open_media2_soft(p))
                except Exception:
                    pass
            q = [p for p in list(data.get("vid_queue") or []) if p and Path(p).is_file()]
            if q:
                try:
                    self.capture.vid_queue = q
                    idx = max(0, min(len(q) - 1, int(data.get("vid_queue_index", 0) or 0)))
                    self.capture.vid_queue_index = idx
                    mode = str(data.get("vid_queue_mode", "one") or "one")
                    self.capture.vid_queue_mode = mode
                    try:
                        if hasattr(self, "combo_vidq_mode"):
                            for i in range(self.combo_vidq_mode.count()):
                                if self.combo_vidq_mode.itemData(i) == mode:
                                    self.combo_vidq_mode.setCurrentIndex(i)
                                    break
                    except Exception:
                        pass
                    self._vidq_refresh_label()
                except Exception:
                    pass
            try:
                self.preview_capture.update()
            except Exception:
                pass
        except Exception as e:
            print("[reload media]", e)

    def _open_bg_video_soft(self, path):
        """Abre vídeo de fundo sem travar (reusa pipeline se possível)."""
        try:
            if not path or not Path(path).is_file():
                return
            self._load_cap_video(path)
        except Exception as e:
            print("[open bg video soft]", e)

    def _open_media2_soft(self, path):
        """Abre mídia sobre (vídeo 2) de forma leve."""
        try:
            if not path or not Path(path).is_file():
                return
            low = Path(path).suffix.lower()
            if low in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"):
                pix = QPixmap(path)
                if not pix.isNull():
                    try:
                        pix = self._limit_pixmap(pix, 1920)
                    except Exception:
                        pass
                    self.capture.image2 = pix
                    self.capture.show_image2 = True
                    self.capture.vid2_path = path
                    try:
                        self.preview_capture.update()
                    except Exception:
                        pass
                return
            # vídeo 2 — usa o loader deferred existente
            try:
                self.capture.vid2_path = path
                self.capture.show_image2 = True
                self._pending_video2_path = path
                QTimer.singleShot(40, lambda: self._load_cap_video2_deferred())
            except Exception:
                pass
        except Exception as e:
            print("[open media2 soft]", e)

    def save_setup_dialog(self):
        """Salva setup completo (estilo vMix) em arquivo .json escolhido pelo usuário."""
        try:
            default_dir = _app_data_dir() / "Setups"
            default_dir.mkdir(parents=True, exist_ok=True)
            path, _ = QFileDialog.getSaveFileName(
                self, "Salvar setup (cena completa)",
                str(default_dir / "setup.json"),
                "Setup A Media (*.json);;Todos (*.*)",
            )
            if not path:
                return
            if not str(path).lower().endswith(".json"):
                path = str(path) + ".json"
            state = self._collect_scene_state()
            state["version"] = 2
            state["kind"] = "a_media_setup"
            import json
            Path(path).write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            # também atualiza o backup automático
            try:
                self._save_scene_backup(quiet=True)
            except Exception:
                pass
            self._set_pvw_status(f"Setup salvo · {Path(path).name}")
            QMessageBox.information(
                self, "Setup salvo",
                f"Setup salvo com sucesso:\n{path}\n\n"
                "Inclui textos, posições, cores, fila e caminhos das mídias."
            )
        except Exception as e:
            QMessageBox.warning(self, "Salvar setup", str(e))

    def load_setup_dialog(self):
        """Abre setup salvo e restaura estado + mídias."""
        try:
            default_dir = _app_data_dir() / "Setups"
            try:
                default_dir.mkdir(parents=True, exist_ok=True)
            except Exception:
                pass
            path, _ = QFileDialog.getOpenFileName(
                self, "Abrir setup",
                str(default_dir),
                "Setup A Media (*.json);;Todos (*.*)",
            )
            if not path:
                return
            import json
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                QMessageBox.warning(self, "Abrir setup", "Arquivo inválido.")
                return
            # grava como backup atual e restaura pelo mesmo pipeline
            try:
                bp = self._scene_backup_path()
                bp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass
            ok = self._restore_scene_backup()
            if ok:
                self._set_pvw_status(f"Setup carregado · {Path(path).name}")
            else:
                QMessageBox.warning(self, "Abrir setup", "Não foi possível restaurar o setup.")
        except Exception as e:
            QMessageBox.warning(self, "Abrir setup", str(e))

    def showEvent(self, event):
        super().showEvent(event)
        try:
            # Equilibra painéis depois do maximize (várias passagens = DPI/1º paint)
            QTimer.singleShot(0, self._apply_balanced_splitters)
            QTimer.singleShot(30, self._adapt_layout_to_size)
            QTimer.singleShot(50, self._apply_balanced_splitters)
            QTimer.singleShot(150, self._apply_balanced_splitters)
            QTimer.singleShot(400, self._apply_balanced_splitters)
            QTimer.singleShot(800, self._apply_balanced_splitters)
            QTimer.singleShot(1200, self._apply_balanced_splitters)
        except Exception:
            pass
        # Restaura backup só uma vez por sessão, se ainda não houver cena carregada
    def _maybe_offer_restore_scene(self):
        """Se houver backup recente, pergunta se deseja restaurar a última cena."""
        try:
            path = self._scene_backup_path()
            if not path.is_file():
                return
            # só oferece se backup tiver menos de 7 dias
            age = time.time() - path.stat().st_mtime
            if age > 7 * 24 * 3600:
                return
            import json
            data = json.loads(path.read_text(encoding="utf-8"))
            when = str((data or {}).get("saved_at", "") or "")
            msg = "Foi encontrado um backup da última cena"
            if when:
                msg += f" ({when})"
            msg += ".\n\nDeseja restaurar cronômetro, textos, posições e fila de vídeos?"
            r = QMessageBox.question(
                self,
                "Restaurar última cena",
                msg,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes,
            )
            if r == QMessageBox.Yes:
                self._restore_scene_backup()
        except Exception as e:
            print("[offer restore]", e)

    def closeEvent(self, event):
        # Confirmação antes de fechar
        try:
            if not getattr(self, "_force_quit", False):
                r = QMessageBox.question(
                    self,
                    "Fechar o programa",
                    "Tem certeza que deseja fechar o A Media Presenter?\n\n"
                    "Um backup da cena atual será salvo automaticamente.",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                if r != QMessageBox.Yes:
                    event.ignore()
                    return
        except Exception:
            pass

        # Backup da cena antes de desligar tudo
        try:
            self._save_scene_backup(quiet=True)
        except Exception:
            pass
        try:
            self._save_settings(quiet=True)
        except Exception:
            pass
        try:
            self._save_text_memories()
        except Exception:
            pass
        # v1.3.0: desliga o servidor do controle remoto.
        try:
            self._remote_stop()
        except Exception:
            pass
        # v1.6.0: para a thread do motor do mosaico.
        try:
            self._mosaic_engine_stop()
        except Exception:
            pass
        # v1.6.2: para a thread do motor de frames da captura.
        try:
            self._cap_engine_stop()
        except Exception:
            pass
        # para timers primeiro (evita tick após widgets destruídos → freeze/crash)
        for name in (
            "_slide_timer", "_slide_fade_timer", "_studio_header_timer",
            "_timeline_timer", "_scene_backup_timer", "_device_watch_timer",
            "_remote_timer", "timer", "_timer", "tick",
        ):
            try:
                t = getattr(self, name, None)
                if t is not None:
                    t.stop()
            except Exception:
                pass
        try:
            if getattr(self, "preview", None) is not None and hasattr(self.preview, "_timer"):
                self.preview._timer.stop()
        except Exception:
            pass
        try:
            if getattr(self, "preview_capture", None) is not None and hasattr(self.preview_capture, "_timer"):
                self.preview_capture._timer.stop()
        except Exception:
            pass
        try:
            self.capture.slide_running = False
        except Exception:
            pass
        try:
            self.running = False
            self.running_cap = False
        except Exception:
            pass
        try:
            self.close_all_outputs()
        except Exception:
            pass
        try:
            self.close_weekday()
        except Exception:
            pass
        try:
            for w in list(getattr(self, "capture_outputs", {}).values()):
                try:
                    w.close()
                except Exception:
                    pass
            if hasattr(self, "capture_outputs"):
                self.capture_outputs.clear()
        except Exception:
            pass
        try:
            self._stop_cap_bg_media()
        except Exception:
            pass
        try:
            self._stop_cap_media2()
        except Exception:
            pass
        try:
            self.capture_stop_camera()
        except Exception:
            pass
        event.accept()
        try:
            super().closeEvent(event)
        except Exception:
            pass


def main():
    try:
        import os
        os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
        os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
        # ao lado do .exe: cwd portátil (configs, setups, backups)
        if getattr(sys, "frozen", False):
            try:
                os.chdir(str(Path(sys.executable).resolve().parent))
            except Exception:
                pass
    except Exception:
        pass
    try:
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )
    except Exception:
        pass
    app = QApplication(sys.argv)
    app.setApplicationName("A Media Cronometro")
    app.setOrganizationName("A Media Presenter")
    try:
        app.setFont(QFont("Segoe UI", 10))
    except Exception:
        app.setFont(QFont("Arial", 10))
    try:
        app.setStyleSheet(APP_CONTROL_QSS)
    except Exception:
        pass
    # evita crash silencioso em slots Qt — agora também registra em arquivo
    try:
        def _excepthook(t, v, tb):
            try:
                import traceback
                traceback.print_exception(t, v, tb)
            except Exception:
                pass
            try:
                log_error("excepthook", v)
            except Exception:
                pass
        sys.excepthook = _excepthook
    except Exception:
        pass
    w = CronometroApp()
    try:
        QTimer.singleShot(0, lambda: w._polish_spinboxes(w))
    except Exception:
        pass
    try:
        # respeita a geometria salva em settings.json (maximizado ou janela)
        if getattr(w, "_restored_maximized", True):
            w.showMaximized()
        else:
            w.show()
    except Exception:
        w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
