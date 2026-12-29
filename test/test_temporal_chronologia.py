"""TemporalNER and NumberNER rows on real sentences in five languages.

Dates and durations are read with chronologia. The anchor is Wednesday
2025-06-18 10:30, so every expected instant is date arithmetic on it. The
entity value is the words of the sentence the reader consumed.
"""
from datetime import datetime, timezone

import pytest

from simple_NER.annotators.factory import create_pipeline
from simple_NER.annotators.numbers_ner import NumberNER
from simple_NER.annotators.temporal_ner import TemporalNER

ANCHOR = datetime(2025, 6, 18, 10, 30)
TOMORROW = "2025-06-19T00:00:00"
DEC_5 = "2025-12-05T00:00:00"
DEC_25 = "2025-12-25T00:00:00"

DATES = [
    ("en-us", "meeting tomorrow", "tomorrow", TOMORROW),
    ("en-us", "see you tomorrow at 3pm", "tomorrow at 3pm", "2025-06-19T15:00:00"),
    ("en-us", "see you tomorrow at three pm", "tomorrow at three pm", "2025-06-19T15:00:00"),
    ("en-us", "the party is on december fifth", "on december fifth", DEC_5),
    ("en-us", "the party is on december 5th", "on december 5th", DEC_5),
    ("en-us", "on the 5th of december", "on the 5th of december", DEC_5),
    ("en-us", "the twenty fifth of december", "the twenty fifth of december", DEC_25),
    ("de-de", "Treffen morgen um 15 Uhr", "morgen um 15 Uhr", "2025-06-19T15:00:00"),
    ("de-de", "am fünften Dezember", "am fünften Dezember", DEC_5),
    ("de-de", "am 5. Dezember", "am 5. Dezember", DEC_5),
    ("de-de", "am fünfzehnten Juni um drei Uhr nachmittags", "am fünfzehnten Juni um drei Uhr nachmittags",
     "2026-06-15T15:00:00"),
    ("es-es", "nos vemos mañana", "mañana", TOMORROW),
    ("es-es", "el 5 de diciembre", "el 5 de diciembre", DEC_5),
    ("es-es", "el cinco de diciembre", "el cinco de diciembre", DEC_5),
    ("es-es", "el veinticinco de diciembre", "el veinticinco de diciembre", DEC_25),
    ("es-es", "mañana a las tres de la tarde", "mañana a las tres de la tarde", "2025-06-19T15:00:00"),
    ("fr-fr", "rendez-vous demain", "demain", TOMORROW),
    ("fr-fr", "le 5 décembre", "le 5 décembre", DEC_5),
    ("fr-fr", "le cinq décembre", "le cinq décembre", DEC_5),
    ("fr-fr", "le vingt-cinq décembre", "le vingt-cinq décembre", DEC_25),
    ("pt-pt", "vemos-nos amanhã", "amanhã", TOMORROW),
    ("pt-pt", "amanhã às três da tarde", "amanhã às três da tarde", "2025-06-19T15:00:00"),
    ("pt-pt", "no dia 25 de dezembro às 15h", "no dia 25 de dezembro às 15h", "2025-12-25T15:00:00"),
    ("pt-pt", "no dia vinte e cinco de dezembro", "no dia vinte e cinco de dezembro", DEC_25),
]

# (language, sentence, hour and minute of the anchor on 2025-06-18, value, instant)
PARTS_OF_THE_DAY = [
    ("en-us", "see you tomorrow morning", (10, 30), "tomorrow morning", "2025-06-19T09:00:00"),
    ("en-us", "see you tonight", (10, 30), "tonight", "2025-06-18T22:30:00"),
    ("en-us", "see you tonight", (22, 0), "tonight", "2025-06-18T22:30:00"),
    ("en-us", "see you tonight", (23, 15), "tonight", "2025-06-18T23:15:00"),
    ("en-us", "meeting tomorrow at 6 pm for 3 hours", (10, 30), "tomorrow at 6 pm for 3 hours",
     "2025-06-19T18:00:00"),
    ("en-us", "see you tomorrow at noon", (10, 30), "tomorrow at noon", "2025-06-19T12:00:00"),
    ("pt-pt", "amanhã de manhã há reunião", (10, 30), "amanhã de manhã", "2025-06-19T09:00:00"),
    ("de-de", "wir sehen uns morgen abend", (10, 30), "morgen abend", "2025-06-19T21:00:00"),
    ("fr-fr", "on se voit demain matin", (10, 30), "demain matin", "2025-06-19T08:00:00"),
]

# 2025-06-20 is the Friday after the anchor.
UNTIL = [
    ("en-us", "until friday the shop is closed", "until friday", "2025-06-20T00:00:00"),
    ("en-us", "the shop is closed until friday", "friday", "2025-06-20T00:00:00"),
    ("en-us", "until tomorrow morning the shop is closed", "until tomorrow morning", "2025-06-19T09:00:00"),
    ("de-de", "bis Freitag geschlossen", "bis Freitag", "2025-06-20T00:00:00"),
    ("pt-pt", "até sexta-feira está fechado", "até sexta-feira", "2025-06-20T00:00:00"),
]

MINUTE, HOUR, DAY = 60, 3600, 86400
DURATIONS = [
    ("en-us", "wait five minutes", "five minutes", 5 * MINUTE),
    ("en-us", "wait 3 days", "3 days", 3 * DAY),
    ("en-us", "see you in three days", "three days", 3 * DAY),
    ("en-us", "it takes two hours and thirty minutes", "two hours and thirty minutes", 2 * HOUR + 30 * MINUTE),
    ("en-us", "wait ten minutes and twenty seconds", "ten minutes and twenty seconds", 10 * MINUTE + 20),
    ("de-de", "warte fünf Minuten", "fünf Minuten", 5 * MINUTE),
    ("de-de", "das dauert zwei Stunden", "zwei Stunden", 2 * HOUR),
    ("de-de", "wir sehen uns in drei Tagen", "drei Tagen", 3 * DAY),
    ("es-es", "espera cinco minutos", "cinco minutos", 5 * MINUTE),
    ("es-es", "tarda dos horas", "dos horas", 2 * HOUR),
    ("es-es", "nos vemos dentro de tres días", "tres días", 3 * DAY),
    ("fr-fr", "attends cinq minutes", "cinq minutes", 5 * MINUTE),
    ("fr-fr", "ça dure deux heures", "deux heures", 2 * HOUR),
    ("fr-fr", "on se voit dans trois jours", "trois jours", 3 * DAY),
    ("pt-pt", "espera cinco minutos", "cinco minutos", 5 * MINUTE),
    ("pt-pt", "demora duas horas", "duas horas", 2 * HOUR),
    ("en-us", "the project takes 3 months", "3 months", 92 * DAY),
    ("en-us", "it lasted two years", "two years", 730 * DAY),
    ("pt-pt", "dura dois anos", "dois anos", 730 * DAY),
    ("es-es", "durante tres meses", "durante tres meses", 92 * DAY),
    ("fr-fr", "pendant trois mois", "pendant trois mois", 92 * DAY),
    ("de-de", "das dauert drei Monate", "drei Monate", 92 * DAY),
    ("nl-nl", "het duurt drie maanden", "drie maanden", 92 * DAY),
    ("ca-es", "dura tres mesos", "tres mesos", 92 * DAY),
    ("gl-es", "dura tres meses", "tres meses", 92 * DAY),
]

NUMBERS = [
    ("en-us", "I have three hundred apples", "three hundred", "300"),
    ("de-de", "ich habe dreihundert Äpfel", "dreihundert", "300"),
    ("es-es", "tengo trescientas manzanas", "trescientas", "300"),
    ("fr-fr", "j'ai trois cents pommes", "trois cents", "300"),
    ("pt-pt", "tenho trezentas maçãs", "trezentas", "300"),
]

# 2025-12-25 is a Thursday and 2025-06-23 is the Monday after the anchor.
SPOKEN = [
    ("es-es", "el 25 de diciembre", "relative_date", "jueves, veinticinco de diciembre"),
    ("pt-pt", "no dia 25 de dezembro", "relative_date", "quinta-feira, vinte e cinco de dezembro"),
    ("en-us", "on december 25th 2027", "relative_date", "Saturday, December twenty-fifth twenty twenty-seven"),
    ("ast-es", "vémonos el llunes", "relative_date", "llunes, ventitrés de xunu"),
    ("ca-es", "ens veiem dilluns", "relative_date", "dilluns, vint-i-tres de juny"),
    ("cs-cz", "příští pondělí", "relative_date", "pondělí dvacátého třetího června"),
    ("da-dk", "vi ses på mandag", "relative_date", "mandag den treogtyvende juni"),
    ("de-de", "wir sehen uns am Montag", "relative_date", "Montag, dreiundzwanzigster Juni"),
    ("el-gr", "τα λέμε τη Δευτέρα", "relative_date", "Δευτέρα, είκοσι τρεις Ιουνίου"),
    ("en-us", "see you on monday", "relative_date", "Monday, June twenty-third"),
    ("fr-fr", "on se voit lundi", "relative_date", "lundi vingt-trois juin"),
    ("gl-es", "vémonos o luns", "relative_date", "luns, vinte e tres de xuño"),
    ("it-it", "ci vediamo lunedì", "relative_date", "lunedì, ventitré giugno"),
    ("nl-nl", "we zien elkaar maandag", "relative_date", "maandag, drieëntwintig juni"),
    ("pl-pl", "do zobaczenia w poniedziałek", "relative_date", "poniedziałek, dwudziestego trzeciego czerwca"),
    ("ro-ro", "ne vedem luni", "relative_date", "luni, douăzeci și trei iunie"),
    ("ru-ru", "увидимся в понедельник", "relative_date", "понедельник, двадцать третье июня"),
    ("sv-se", "vi ses på måndag", "relative_date", "måndag tjugotredje juni"),
    ("tr-tr", "pazartesi görüşürüz", "relative_date", "yirmi üç Haziran Pazartesi"),
    ("uk-ua", "побачимося в понеділок", "relative_date", "понеділок, двадцять третє червня"),
    ("en-us", "it was yesterday", "relative_date", "yesterday"),
    ("en-us", "it is today", "relative_date", "today"),
    ("el-gr", "θα σε δω αύριο", "relative_date", "αύριο"),
    ("eu-es", "bihar ikusiko gara", "relative_date", "bihar"),
    ("fa-ir", "فردا می بینمت", "relative_date", "فردا"),
    ("hu-hu", "holnap találkozunk", "relative_date", "holnap"),
    ("en-us", "wait five minutes", "duration", "five minutes"),
    ("en-us", "it takes an hour and a half", "duration", "one hour thirty minutes"),
    ("an-es", "tarda dos horas", "duration", "dos horas"),
    ("ast-es", "tarda una hora", "duration", "una hora"),
    ("ca-es", "dura una hora", "duration", "una hora"),
    ("cs-cz", "trvá to jedna hodina", "duration", "jedna hodina"),
    ("da-dk", "det tager fem minutter", "duration", "fem minutter"),
    ("de-de", "das dauert zwei Stunden", "duration", "zwei Stunden"),
    ("el-gr", "περίμενε μία ώρα", "duration", "μία ώρα"),
    ("es-es", "tarda dos horas", "duration", "dos horas"),
    ("eu-es", "itxaron bost minutu", "duration", "bost minutu"),
    ("fa-ir", "دو روز صبر کن", "duration", "دو روز"),
    ("fr-fr", "ça dure deux heures", "duration", "deux heures"),
    ("gl-es", "tarda dúas horas", "duration", "dúas horas"),
    ("hu-hu", "egy óra", "duration", "egy óra"),
    ("it-it", "aspetta un minuto", "duration", "un minuto"),
    ("nl-nl", "het duurt twee uur", "duration", "twee uur"),
    ("pl-pl", "to trwa jedna godzina", "duration", "jedna godzina"),
    ("pt-pt", "demora duas horas", "duration", "duas horas"),
    ("ro-ro", "durează o oră", "duration", "o oră"),
    ("ru-ru", "подожди один час", "duration", "один час"),
    ("sv-se", "vänta fem minuter", "duration", "fem minuter"),
    ("tr-tr", "beş dakika bekle", "duration", "beş dakika"),
    ("uk-ua", "це триває одна година", "duration", "одна година"),
]

# chronologia reads these languages and does not write the form.
NOT_SPOKEN = [
    ("lt-lt", "susitiksime rytoj", "relative_date", "rytoj"),
    ("lt-lt", "trunka viena valanda", "duration", "viena valanda"),
    ("mwl-pt", "spera cinco minutos", "duration", "cinco minutos"),
]


def _entities(text, lang, entity_type):
    ner = TemporalNER(anchor_date=ANCHOR, lang=lang)
    return [e for e in ner.extract_entities(text) if e.entity_type == entity_type]


@pytest.mark.parametrize("lang,text,value,iso", DATES)
def test_date_value_and_instant(lang, text, value, iso):
    found = _entities(text, lang, "relative_date")
    assert [(e.value, e.data["isoformat"]) for e in found] == [(value, iso)]


@pytest.mark.parametrize("lang,text,clock,value,iso", PARTS_OF_THE_DAY)
def test_a_part_of_the_day_is_its_middle(lang, text, clock, value, iso):
    ner = TemporalNER(anchor_date=datetime(2025, 6, 18, *clock), lang=lang)
    found = [e for e in ner.extract_entities(text) if e.entity_type == "relative_date"]
    assert [(e.value, e.data["isoformat"]) for e in found] == [(value, iso)]


@pytest.mark.parametrize("lang,text,value,iso", UNTIL)
def test_until_gives_the_day_that_it_names(lang, text, value, iso):
    anchor = datetime(2025, 6, 18, 10, 30, 12, 345678)
    for start in (anchor, anchor.replace(tzinfo=timezone.utc)):
        ner = TemporalNER(anchor_date=start, lang=lang)
        found = [e for e in ner.extract_entities(text) if e.entity_type == "relative_date"]
        assert [(e.value, e.data["isoformat"]) for e in found] == [(value, iso)]


@pytest.mark.parametrize("lang,text,value,seconds", DURATIONS)
def test_duration_value_and_length(lang, text, value, seconds):
    found = _entities(text, lang, "duration")
    assert [(e.value, e.data["total_seconds"]) for e in found] == [(value, seconds)]


@pytest.mark.parametrize("lang,text,entity_type,spoken", SPOKEN)
def test_spoken_form(lang, text, entity_type, spoken):
    assert [e.data["spoken"] for e in _entities(text, lang, entity_type)] == [spoken]


@pytest.mark.parametrize("lang,text,entity_type,value", NOT_SPOKEN)
def test_no_spoken_field_without_a_writer(lang, text, entity_type, value):
    found = _entities(text, lang, entity_type)
    assert [(e.value, "spoken" in e.data) for e in found] == [(value, False)]


@pytest.mark.parametrize("lang,text,value,number", NUMBERS)
def test_written_number(lang, text, value, number):
    found = list(NumberNER(lang=lang).extract_entities(text))
    assert [(e.value, e.data["number"]) for e in found] == [(value, number)]


def test_day_word_of_a_date_is_no_duration():
    assert _entities("no dia 5 de dezembro", "pt-pt", "duration") == []


@pytest.mark.parametrize("lang", ["ja-jp", "zh-cn"])
def test_language_without_locale_keeps_the_other_entities(lang):
    pipeline = create_pipeline(["email", "temporal"], lang=lang)
    found = pipeline.process("mail a@b.com tomorrow about 5 minutes")
    assert [(e.entity_type, e.value) for e in found] == [("email", "a@b.com")]
