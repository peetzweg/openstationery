"""Printed labels. Index weekdays by Python weekday, independent of column order."""
import calendar
import re

LANGUAGES={
    'en':'English',
    'es':'Español',
    'fr':'Français',
    'de':'Deutsch',
    'pt':'Português',
    'hi':'हिन्दी',
    'ko':'한국어',
    'zh-Hans':'简体中文',
    'zh-Hant':'繁體中文',
    'ja':'日本語',
}

# Face (None = keep template's Latin display face), month suffix or (full, short) tuple,
# compact weekdays, full weekdays (pattern or tuple), label dictionary
LABELS={
    'ko':('kr','월','월화수목금토일','{}요일',{
        'notes':'메모','days':'일','month':'월','wk':'주','week':'주','day':'일',
        'agenda':'일정','reminder':'메모','weekend plans':'주말 계획',
        'hold':'보류','confirmed':'확정','away':'외출',
    }),
    'zh-Hans':('sc','月','一二三四五六日','星期{}',{
        'notes':'备注','days':'天','month':'月','wk':'周','week':'周','day':'日',
        'agenda':'日程','reminder':'提醒','weekend plans':'周末计划',
        'hold':'待定','confirmed':'已定','away':'外出',
    }),
    'zh-Hant':('tc','月','一二三四五六日','星期{}',{
        'notes':'備註','days':'天','month':'月','wk':'週','week':'週','day':'日',
        'agenda':'日程','reminder':'提醒','weekend plans':'週末計畫',
        'hold':'待定','confirmed':'已定','away':'外出',
    }),
    'ja':('jp','月','月火水木金土日','{}曜日',{
        'notes':'メモ','days':'日','month':'月','wk':'週','week':'週','day':'日',
        'agenda':'予定','reminder':'控え','weekend plans':'週末の予定',
        'hold':'仮','confirmed':'確定','away':'不在',
    }),
    'es':(None,(
        ('Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'),
        ('Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'),
    ),(
        ('Lu','Ma','Mi','Ju','Vi','Sá','Do'),
        ('Lun','Mar','Mié','Jue','Vie','Sáb','Dom'),
    ),('Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'),{
        'notes':'Notas','days':'Días','month':'Mes','wk':'Sem','week':'Semana','day':'Día',
        'agenda':'Agenda','reminder':'Aviso','weekend plans':'Planes del fin de semana',
        'hold':'Pendiente','confirmed':'Confirmado','away':'Fuera',
    }),
    'fr':(None,(
        ('Janvier','Février','Mars','Avril','Mai','Juin','Juillet','Août','Septembre','Octobre','Novembre','Décembre'),
        ('Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc'),
    ),(
        ('Lu','Ma','Me','Je','Ve','Sa','Di'),
        ('Lun','Mar','Mer','Jeu','Ven','Sam','Dim'),
    ),('Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche'),{
        'notes':'Notes','days':'Jours','month':'Mois','wk':'Sem','week':'Semaine','day':'Jour',
        'agenda':'Agenda','reminder':'Rappel','weekend plans':'Week-end',
        'hold':'Option','confirmed':'Confirmé','away':'Absent',
    }),
    'de':(None,(
        ('Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'),
        ('Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez'),
    ),(
        ('Mo','Di','Mi','Do','Fr','Sa','So'),
        ('Mo','Di','Mi','Do','Fr','Sa','So'),
    ),('Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'),{
        'notes':'Notizen','days':'Tage','month':'Monat','wk':'KW','week':'Woche','day':'Tag',
        'agenda':'Termine','reminder':'Merken','weekend plans':'Wochenende',
        'hold':'Offen','confirmed':'Fix','away':'Unterwegs',
    }),
    'pt':(None,(
        ('Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'),
        ('Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'),
    ),(
        ('Se','Te','Qa','Qi','Sx','Sá','Do'),
        ('Seg','Ter','Qua','Qui','Sex','Sáb','Dom'),
    ),('Segunda','Terça','Quarta','Quinta','Sexta','Sábado','Domingo'),{
        'notes':'Notas','days':'Dias','month':'Mês','wk':'Sem','week':'Semana','day':'Dia',
        'agenda':'Agenda','reminder':'Lembrete','weekend plans':'Fim de semana',
        'hold':'Reserva','confirmed':'Confirmado','away':'Fora',
    }),
    'hi':('hi',(
        ('जनवरी','फ़रवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर'),
        ('जन','फ़र','मार्च','अप्रै','मई','जून','जुला','अग','सित','अक्टू','नवं','दिस'),
    ),(
        ('सो','मं','बु','गु','शु','श','र'),
        ('सोम','मंगल','बुध','गुरु','शुक्र','शनि','रवि'),
    ),('सोमवार','मंगलवार','बुधवार','गुरुवार','शुक्रवार','शनिवार','रविवार'),{
        'notes':'नोट्स','days':'दिन','month':'माह','wk':'सप्त','week':'सप्ताह','day':'दिन',
        'agenda':'कार्य','reminder':'स्मरण','weekend plans':'सप्ताहांत',
        'hold':'रोक','confirmed':'पक्का','away':'बाहर',
    }),
}


def _match_case(text, reference):
    if reference and reference.isupper():
        return text.upper()
    return text


class Labels:
    lang='en'

    def month_label(self,m,english=None):
        if self.lang=='en':
            return english or calendar.month_name[m]
        months=LABELS[self.lang][1]
        if isinstance(months,str):
            return str(m)+months
        full,short=months
        if english:
            prefix=re.match(r'^(\d{2}\s+)(.+)$',english)
            if prefix:
                head,tail=prefix.groups()
                picked=short[m-1] if len(tail)<=3 else full[m-1]
                return head+_match_case(picked,tail)
            if len(english)<=3:
                return _match_case(short[m-1],english)
            return _match_case(full[m-1],english)
        return full[m-1]

    def weekday_label(self,day,english,full=False):
        if self.lang=='en':
            return english
        _, _, compact, full_days, _ = LABELS[self.lang]
        if isinstance(compact,str):
            return full_days.format(compact[day]) if full else compact[day]
        if full:
            return _match_case(full_days[day],english)
        two,three=compact
        return _match_case(two[day] if len(english)<=2 else three[day],english)

    def label(self,english):
        if self.lang=='en':
            return english
        table=LABELS[self.lang][4]
        text=table[english.lower()]
        return _match_case(text,english)

    def type_style(self,text,font,tracking=0):
        if self.lang!='en':
            face=LABELS[self.lang][0]
            if face and not str(text).isascii():
                return face,0
        return font,tracking
