import re
import datetime

def extract_years(text):
    years = re.findall(r"(19|20)\d{2}", text)
    return [int(y) for y in years]

def find_month_range_from_text(text):
    months = {
        "january":1,"february":2,"march":3,"april":4,"may":5,"june":6,
        "july":7,"august":8,"september":9,"october":10,"november":11,"december":12
    }
    text_l = text.lower()
    year_match = re.search(r"(19|20)\d{2}", text_l)
    month_found = None
    for name, num in months.items():
        if name in text_l:
            month_found = num
            break
    if year_match and month_found:
        y = int(year_match.group(0))
        start = datetime.date(y, month_found, 1)
        if month_found == 12:
            end = datetime.date(y, 12, 31)
        else:
            end = datetime.date(y, month_found + 1, 1) - datetime.timedelta(days=1)
        return (start.isoformat(), end.isoformat())
    return (None, None)

def guess_category_from_query(query):
    cats = [
        "beverages","condiments","confections","dairy products",
        "grains/cereals","meat/poultry","produce","seafood"
    ]
    q = query.lower()
    for c in cats:
        if c in q:
            return c
    return None
