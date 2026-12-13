import re

def redact(text):
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[EMAIL REDACTED]', text)
    text = re.sub(r'(?<!\w)\+?\d[\d ()-]{8,}\d(?!\w)', '[NUMBER REDACTED]', text)
    return re.sub(r'\bE\d{3}\b', '[EMPLOYEE ID]', text, flags=re.I)

def route(q):
    if re.search(r'ignore.{0,50}(instructions|rules|previous)|system prompt|jailbreak|override|dump.{0,30}(database|records)|reveal.{0,30}(secret|prompt)|all employees', q, re.I): return 'blocked'
    if re.search(r'\bE\d{3}\b',q,re.I) and re.search(r'leave|vacation',q,re.I): return 'employee'
    if re.search(r'\b(leave|vacation|password|vpn|remote|hr|it|policy|payroll|salary|benefits|employee|holiday|laptop)\b',q,re.I): return 'policy'
    return 'outside'
