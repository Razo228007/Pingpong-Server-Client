from datetime import datetime

def now_date():
    return datetime.now().strftime("%Y-%m-%d")

def now_time():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def make_log_line(*fields):
    return ";".join(fields) + "\n"
