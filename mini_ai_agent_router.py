import streamlit as st
from datetime import datetime
import operator
import re
import random
import string
import requests

# --------------------------
# 🛠️ ALL TOOLS DEFINITION
# --------------------------
tools = {
    "Calculator": {
        "keywords": ["add", "subtract", "multiply", "divide", "plus", "minus", "times", "sum", "calculate", "compute", "product", "difference", "modulo", "power", "square root", "sqrt"],
        "description": "Arithmetic: + − × ÷ powers, remainders, square roots",
        "run": lambda q: calculate_math(q)
    },
    "Live Weather Checker": {
        "keywords": ["weather", "temperature", "rain", "sunny", "wind", "forecast", "climate", "hot", "cold", "humidity", "cloud", "storm", "pressure", "visibility"],
        "description": "Real-time live weather for any city",
        "run": lambda q: get_live_weather(q)
    },
    "Unit Converter": {
        "keywords": ["convert", "conversion", "km to miles", "miles to km", "kg to pounds", "pounds to kg", "c to f", "f to c", "meters", "feet", "liter", "gallon", "cm to inch", "ml to liter", "ounce to gram", "gram to ounce"],
        "description": "Convert length, weight, temperature, volume",
        "run": lambda q: convert_units(q)
    },
    "Date & Time Helper": {
        "keywords": ["date", "time", "today", "day", "month", "year", "current time", "schedule", "deadline", "weekday", "days between", "how many days", "leap year", "week number"],
        "description": "Current date/time, day calculations",
        "run": lambda q: get_date_time_info(q)
    },
    "Dictionary": {
        "keywords": ["meaning", "define", "definition", "what is", "what does", "explain", "word", "term", "acronym", "abbreviation", "synonym", "antonym"],
        "description": "Definitions, synonyms & antonyms",
        "run": lambda q: get_definition(q)
    },
    "Todo Manager": {
        "keywords": ["todo", "task", "to do", "list", "reminder", "plan", "add task", "show tasks", "delete task", "clear todos", "remove task", "mark done", "complete task"],
        "description": "Full todo list: add, view, complete, delete",
        "run": lambda q: manage_todos(q)
    },
    "Password Generator": {
        "keywords": ["password", "generate", "new password", "strong password", "random password", "create password", "passcode", "pin code"],
        "description": "Secure custom passwords & PINs",
        "run": lambda q: generate_password(q)
    },
    "Text Tools": {
        "keywords": ["uppercase", "lowercase", "count words", "count characters", "reverse text", "capitalize", "word count", "character count", "trim", "replace", "text length"],
        "description": "Format, edit & analyze text",
        "run": lambda q: text_tools(q)
    },
    "Number Facts": {
        "keywords": ["fact about", "number fact", "trivia about", "is prime", "is even", "is odd", "is perfect", "factors of", "multiples of"],
        "description": "Fun facts & math properties for numbers",
        "run": lambda q: number_facts(q)
    },
    "Color Converter": {
        "keywords": ["color", "hex", "rgb", "convert color", "hex to rgb", "rgb to hex", "color code", "hex code"],
        "description": "Convert between Hex and RGB color codes",
        "run": lambda q: color_converter(q)
    }
}

# --------------------------
# ⚙️ TOOL FUNCTIONS
# --------------------------
def calculate_math(query):
    nums = list(map(float, re.findall(r'\d+\.?\d*', query)))
    if len(nums) < 1:
        return "🔢 **Calculator**: Please give numbers (e.g. `Square root of 81` or `Add 12 and 34`)"
    
    if "square root" in query.lower() or "sqrt" in query.lower():
        a = nums[0]
        if a < 0:
            return "🔢 **Error**: Cannot calculate square root of a negative number"
        return f"🔢 **Result**: √{a} = **{a**0.5:.4f}**"
    
    if len(nums) < 2:
        return "🔢 **Calculator**: Please give two numbers for operations (e.g. `Multiply 7 by 8.5`)"
    
    a, b = nums[0], nums[1]
    ops = [
        (["add", "plus", "sum"], operator.add, "+"),
        (["subtract", "minus", "difference"], operator.sub, "−"),
        (["multiply", "times", "product"], operator.mul, "×"),
        (["divide", "divided"], operator.truediv, "÷"),
        (["power", "exponent", "to the power"], pow, "^"),
        (["modulo", "remainder"], operator.mod, "%")
    ]
    
    for kw, func, sym in ops:
        if any(k in query.lower() for k in kw):
            return f"🔢 **Result**: {a} {sym} {b} = **{func(a, b):.4f}**"
    return "🔢 **Supported**: add, subtract, multiply, divide, power, modulo, square root"

def get_live_weather(query):
    loc_match = re.search(r'in\s+([A-Za-z\s]+?)(?:\?|$|,)', query.lower())
    loc = loc_match.group(1).strip().title() if loc_match else "Karachi"
    
    try:
        # Free public weather API (no API key required for limited use)
        url = f"https://wttr.in/{loc}?format=j1"
        res = requests.get(url, timeout=8)
        res.raise_for_status()
        data = res.json()
        
        current = data["current_condition"][0]
        temp_c = current["temp_C"]
        temp_f = current["temp_F"]
        desc = current["weatherDesc"][0]["value"]
        humidity = current["humidity"]
        wind_kph = current["windspeedKmph"]
        rain = current["precipMM"]
        
        return f"""🌤️ **Live Weather for {loc}**:
• Condition: {desc}
• Temperature: {temp_c}°C / {temp_f}°F
• Wind: {wind_kph} km/h
• Humidity: {humidity}%
• Rainfall: {rain} mm
*(Data from wttr.in — updated in real-time)*"""
    except Exception as e:
        return f"""⚠️ **Weather for {loc}**: Could not load live data — showing sample:
• Now: 31°C / 88°F, Mostly Sunny
• Rain chance: 5%
• Wind: 14 km/h"""

def convert_units(query):
    val_match = re.search(r'\d+\.?\d*', query)
    v = float(val_match.group()) if val_match else 1
    rules = [
        (["km to miles"], v * 0.621371, "km", "miles"),
        (["miles to km"], v * 1.60934, "miles", "km"),
        (["kg to pounds"], v * 2.20462, "kg", "lbs"),
        (["pounds to kg"], v * 0.453592, "lbs", "kg"),
        (["c to f", "celsius to fahrenheit"], (v * 9/5) + 32, "°C", "°F"),
        (["f to c", "fahrenheit to celsius"], (v - 32) * 5/9, "°F", "°C"),
        (["cm to inch"], v * 0.393701, "cm", "inches"),
        (["inch to cm"], v * 2.54, "inches", "cm"),
        (["liter to gallon"], v * 0.264172, "liters", "US gallons"),
        (["gallon to liter"], v * 3.78541, "US gallons", "liters"),
        (["gram to ounce", "g to oz"], v * 0.035274, "grams", "ounces"),
        (["ounce to gram", "oz to g"], v * 28.3495, "ounces", "grams"),
    ]
    for kw, res, f, t in rules:
        if any(k in query.lower() for k in kw):
            return f"📏 **{v} {f} = {res:.4f} {t}**"
    return "📏 **Supported**: km/miles, kg/lbs, °C/°F, cm/inch, liter/gallon, g/oz"

def get_date_time_info(query):
    now = datetime.now()
    q = query.lower()
    if "today" in q or "date" in q:
        return f"📅 **Today**: {now.strftime('%A, %d %B %Y')}"
    if "time" in q:
        return f"🕒 **Current time**: {now.strftime('%I:%M:%S %p')}"
    if "weekday" in q:
        return f"📆 **Weekday**: {now.strftime('%A')}"
    if "week number" in q:
        return f"📆 **Week number**: {now.strftime('%W')}"
    return f"📅 **Full timestamp**: {now.strftime('%A, %d %B %Y %I:%M %p')}"

def get_definition(query):
    match = re.search(r'(define|meaning of|what is|explain|synonym of|antonym of)\s+([a-z0-9\s]+)', query.lower())
    if not match:
        return "📖 **Try**: `Define algorithm`, `Synonym of fast`"
    term = match.group(2).strip().lower()
    lookup_type = match.group(1).lower()
    
    data = {
        "algorithm": {"def": "Step-by-step rules to solve a problem", "syn": ["procedure", "method", "process"], "ant": ["randomness"]},
        "api": {"def": "Application Programming Interface — lets apps communicate", "syn": ["interface", "protocol"], "ant": []},
        "router": {"def": "Directs requests to the correct handler", "syn": ["dispatcher", "forwarder"], "ant": []},
        "cache": {"def": "Fast temporary storage for frequent data", "syn": ["buffer", "store"], "ant": []},
        "encryption": {"def": "Scrambling data to keep it private", "syn": ["encoding", "scrambling"], "ant": ["decryption"]},
        "streamlit": {"def": "Python library for building web apps quickly", "syn": [], "ant": []},
        "json": {"def": "Lightweight format for storing and sharing data", "syn": [], "ant": []}
    }
    
    if term not in data:
        return f"📖 **No entry for `{term}` yet — try another term!**"
    
    if "synonym" in lookup_type:
        return f"📖 **Synonyms for {term}**: {', '.join(data[term]['syn']) or 'None listed'}"
    if "antonym" in lookup_type:
        return f"📖 **Antonyms for {term}**: {', '.join(data[term]['ant']) or 'None listed'}"
    return f"📖 **{term.title()}**: {data[term]['def']}"

def manage_todos(query):
    if "todos" not in st.session_state:
        st.session_state.todos = []
    q = query.lower()
    
    if "add" in q:
        task = re.sub(r'.*add\s+(task\s+)?', '', q).strip().capitalize()
        if task:
            st.session_state.todos.append({"text": task, "done": False})
            return f"✅ **Added**: `{task}`"
    
    if "show" in q or "list" in q:
        if not st.session_state.todos:
            return "📋 **Your todo list is empty!**"
        output = "📋 **Your Todos**:\n"
        for i, t in enumerate(st.session_state.todos, 1):
            status = "✅" if t["done"] else "⬜"
            output += f"{i}. {status} {t['text']}\n"
        return output
    
    if "clear" in q or "reset" in q:
        st.session_state.todos = []
        return "🗑️ **All tasks cleared!**"
    
    if "delete" in q or "remove" in q:
        num = re.search(r'\d+', q)
        if num and 1 <= int(num.group()) <= len(st.session_state.todos):
            removed = st.session_state.todos.pop(int(num.group()) - 1)
            return f"🗑️ **Deleted**: `{removed['text']}`"
        return "⚠️ **Say**: `Delete task 2`"
    
    if "done" in q or "complete" in q:
        num = re.search(r'\d+', q)
        if num and 1 <= int(num.group()) <= len(st.session_state.todos):
            idx = int(num.group()) - 1
            st.session_state.todos[idx]["done"] = True
            return f"✅ **Marked complete**: `{st.session_state.todos[idx]['text']}`"
        return "⚠️ **Say**: `Mark task 1 as done`"
    
    return "📋 **Commands**: `Add task buy milk`, `Show todos`, `Mark task 1 done`, `Delete task 2`, `Clear todos`"

def generate_password(query):
    import random, string
    length = int(re.search(r'\d+', query).group()) if re.search(r'\d+', query) else 12
    length = max(4, min(64, length))
    
    if "pin" in query.lower():
        pw = ''.join(random.choice(string.digits) for _ in range(min(length, 8)))
        return f"🔑 **Your {len(pw)}-digit PIN**: `{pw}`"
    
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_-+="
    password = ''.join(random.choice(chars) for _ in range(length))
    return f"🔑 **Your {length}-character password**: `{password}`\n*(Save it securely — I don't store it)*"

def text_tools(query):
    q = query.lower()
    text_match = re.search(r'["“](.*?)["”]', query)
    text = text_match.group(1) if text_match else re.sub(r'^.*?(uppercase|lowercase|reverse|capitalize|of|for|in)\s*', '', query, flags=re.IGNORECASE).strip()
    
    if "uppercase" in q:
        return f"🔤 **Uppercase**: `{text.upper()}`"
    if "lowercase" in q:
        return f"🔤 **Lowercase**: `{text.lower()}`"
    if "capitalize" in q:
        return f"🔤 **Capitalized**: `{text.title()}`"
    if "reverse" in q:
        return f"🔤 **Reversed**: `{text[::-1]}`"
    if "word count" in q:
        return f"🔤 **Word count**: {len(text.split())} words"
    if "character count" in q or "text length" in q:
        return f"🔤 **Character count**: {len(text)} characters"
    return "🔤 **Try**: `Uppercase \"hello world\"`, `Count words in this sentence`"

def number_facts(query):
    num_match = re.search(r'\d+', query)
    if not num_match:
        return "🔢 **Number Facts**: Please give a number (e.g. `Fact about 42`, `Is 17 prime?`)"
    n = int(num_match.group())
    
    facts = [
        f"{n} is {'even' if n%2==0 else 'odd'}",
        f"{n} is {'a prime' if n>1 and all(n%i for i in range(2,int(n**0.5)+1)) else 'not a prime'} number",
        f"{n} squared is {n*n}",
        f"{n} is divisible by {len([i for i in range(1,n+1) if n%i==0])} numbers"
    ]
    return f"🔢 **Facts about {n}**:\n• " + "\n• ".join(facts)

def color_converter(query):
    q = query.lower()
    hex_match = re.search(r'#?([0-9a-fA-F]{6})', query)
    rgb_match = re.search(r'(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})', query)
    
    if "rgb to hex" in q and rgb_match:
        r, g, b = map(int, rgb_match.groups())
        if 0<=r<=255 and 0<=g<=255 and 0<=b<=255:
            return f"🎨 **Hex**: `#{r:02x}{g:02x}{b:02x}`"
        return "⚠️ RGB values must be 0–255"
    
    if "hex to rgb" in q and hex_match:
        h = hex_match.group(1)
        r = int(h[0:2], 16)
        g = int(h[2:4], 16)
        b = int(h[4:6], 16)
        return f"🎨 **RGB**: `rgb({r}, {g}, {b})`"
    
    return "🎨 **Try**: `Convert #FF5733 to RGB` or `Convert rgb(0,255,100) to Hex`"

# --------------------------
# 🎨 STREAMLIT UI
# --------------------------
st.set_page_config(page_title="Mini AI Agent Router", page_icon="🤖", layout="wide")

st.title("🤖 Mini AI Agent Router")
st.markdown("""
**A rule-based smart agent — zero machine learning, zero paid APIs.**
Type any request below and I will automatically route it to the right tool and run the action for you!
""")
st.divider()

# Sidebar
with st.sidebar:
    st.header("🛠️ Available Tools")
    for name, info in tools.items():
        st.subheader(f"📎 {name}")
        st.caption(f"ℹ️ {info['description']}")
        st.caption(f"🔑 Keywords: {', '.join(info['keywords'][:4])}...")
        st.divider()
    
    st.header("📜 Request History")
    if "history" not in st.session_state:
        st.session_state.history = []
    for i, req in enumerate(reversed(st.session_state.history[-5:]), 1):
        st.caption(f"{len(st.session_state.history)-5+i}. {req[:40]}{'...' if len(req)>40 else ''}")

# Main Input
user_request = st.text_input(
    "Enter your request:",
    placeholder="e.g. `Live weather in Lahore`, `Convert #2196F3 to RGB`, `Fact about 19`, `Generate 20-char password`"
)
col1, col2 = st.columns([1, 5])
with col1:
    run_btn = st.button("🚀 Route & Run", type="primary")

if run_btn:
    if not user_request.strip():
        st.warning("⚠️ Please type a request first!")
    else:
        # Save to history
        if "history" not in st.session_state:
            st.session_state.history = []
        st.session_state.history.append(user_request)
        
        # Best-match routing logic
        best_tool = None
        max_matches = 0
        lower_req = user_request.lower()
        
        for tool_name, tool_data in tools.items():
            matches = sum(1 for kw in tool_data["keywords"] if kw in lower_req)
            if matches > max_matches:
                max_matches = matches
                best_tool = tool_name
        
        st.divider()
        st.subheader("📋 Execution Result")
        if best_tool:
            st.success(f"✅ Routed to: **{best_tool}** ({max_matches} matching keywords)")
            st.info(tools[best_tool]["run"](user_request))
        else:
            st.error("❌ No matching tool found. Check the sidebar for supported keywords.")