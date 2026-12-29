"""Printed labels. Index weekdays by Python weekday, independent of column order."""
import calendar

LANGUAGES={'en':'English','ko':'한국어','zh-Hans':'简体中文','zh-Hant':'繁體中文','ja':'日本語'}
# Face, month suffix, compact weekdays, full weekday format, notes, days
LABELS={
    'ko':('kr','월','월화수목금토일','{}요일','메모','일'),
    'zh-Hans':('sc','月','一二三四五六日','星期{}','备注','天'),
    'zh-Hant':('tc','月','一二三四五六日','星期{}','備註','天'),
    'ja':('jp','月','月火水木金土日','{}曜日','メモ','日'),
}


class Labels:
    lang='en'

    def month_label(self,m,english=None):
        if self.lang=='en':
            return english or calendar.month_name[m]
        return str(m)+LABELS[self.lang][1]

    def weekday_label(self,day,english,full=False):
        if self.lang=='en':
            return english
        _,_,days,pattern,*_=LABELS[self.lang]
        return pattern.format(days[day]) if full else days[day]

    def label(self,english):
        if self.lang=='en':
            return english
        return LABELS[self.lang][{'notes':4,'days':5}[english.lower()]]

    def type_style(self,text,font,tracking=0):
        if self.lang!='en' and not str(text).isascii():
            return LABELS[self.lang][0],0
        return font,tracking
