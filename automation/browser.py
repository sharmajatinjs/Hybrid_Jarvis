import webbrowser

def open_website(url_or_query):
    print(f"[BROWSER] Initiating protocol for: {url_or_query}")
    target = url_or_query.lower()
    
    # YouTube Music Search Upgrade
    if "youtube" in target:
        search_term = target.replace("youtube", "").strip()
        if search_term:
            url = f"https://www.youtube.com/results?search_query={search_term.replace(' ', '+')}"
            name = f"YouTube search for {search_term}"
        else:
            url = "https://www.youtube.com"
            name = "YouTube"
            
    elif "google" in target:
        url = "https://www.google.com"
        name = "Google"
    elif "github" in target:
        url = "https://github.com"
        name = "GitHub"
    else:
        url = f"https://www.google.com/search?q={target}"
        name = target

    webbrowser.open(url)
    return f"Opened {name}"