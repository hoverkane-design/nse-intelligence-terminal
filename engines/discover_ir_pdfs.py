import os
import re
import json
import subprocess
from urllib.parse import urljoin

IR_PORTALS = {
    "SCOM": [
        "https://www.safaricom.co.ke/investor-relations",
        "https://www.safaricom.co.ke/investor-relations/financial-results/annual-reports",
        "https://www.safaricom.co.ke/investor-relations/financial-results",
    ],
    "KCB": [
        "https://kcbgroup.com/investor-relations/",
        "https://kcbgroup.com/investor-relations/financial-statements/",
        "https://kcbgroup.com/investor-relations/annual-reports/",
    ],
    "COOP": [
        "https://www.co-opbank.co.ke/financial-statements/",
        "https://www.co-opbank.co.ke/investor-relations/",
        "https://www.co-opbank.co.ke/annual-reports/",
    ],
    "EQTY": [
        "https://equitygroupholdings.com/investor-relations/",
        "https://equitygroupholdings.com/financial-reports/",
    ],
    "NCBA": [
        "https://ke.ncbagroup.com/investor-relations/",
        "https://ncbagroup.com/investor-relations/",
    ],
    "ABSA": [
        "https://www.absabank.co.ke/about-us/absa-kenya-investor-relations/",
        "https://www.absabank.co.ke/investor-relations/",
    ],
    "DTK": [
        "https://dtbafrica.com/investor-relations/",
    ],
    "IMH": [
        "https://www.imbankgroup.com/ke/investor-relations/",
        "https://www.imbankgroup.com/investor-relations/",
    ],
    "SBIC": [
        "https://www.stanbicbank.co.ke/kenya/personal/about-us/investor-relations",
    ],
    "SCBK": [
        "https://www.sc.com/ke/investor-relations/",
    ],
    "FMLY": [
        "https://familybank.co.ke/investor-relations/",
    ],
    "HFCK": [
        "https://www.hfgroup.co.ke/investor-relations",
    ],
    "EABL": [
        "https://www.eabl.com/en/investors/results-and-reports",
        "https://www.eabl.com/en/investors",
    ],
    "BAT": [
        "https://www.batkenya.com/",
    ],
    "KEGN": [
        "https://www.kengen.co.ke/",
    ],
    "KPLC": [
        "https://www.kplc.co.ke/content/item/47/annual-reports",
        "https://www.kplc.co.ke/",
    ],
    "KUKZ": [
        "https://www.kakuzi.co.ke/investor-relations",
        "https://www.kakuzi.co.ke/financial-results",
    ],
    "WTK": [
        "https://williamsontea.com/investor-relations/",
    ],
    "JUB": [
        "https://jubileeinsurance.com/ke/investor-relations/",
    ],
    "BRIT": [
        "https://ke.britam.com/investor-relations",
    ],
    "CIC": [
        "https://cic.co.ke/investor-relations/",
    ],
    "KNRE": [
        "https://www.kenyare.co.ke/financial-reports",
        "https://www.kenyare.co.ke/annual-reports",
    ],
    "NSE": [
        "https://www.nse.co.ke/investor-relations/",
    ],
    "CTUM": [
        "https://centum.co.ke/investor-relations/",
    ],
    "CARB": [
        "https://carbacid.co.ke/investor-relations/",
        "https://carbacid.co.ke/",
    ],
    "UNGA": [
        "https://unga-group.com/investor-relations/",
    ],
    "FIB_RESEARCH": [
        "https://fib.co.ke/research/",
        "https://fib.co.ke/corporate-actions/",
    ]
}

def curl_html(url: str) -> str:
    try:
        cmd = [
            "curl.exe", "-s", "-L", "--connect-timeout", "5", "--max-time", "10",
            "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            url
        ]
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=12,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
        )
        return res.stdout or ""
    except Exception:
        return ""

if __name__ == "__main__":
    found_pdfs = {}
    for ticker, urls in IR_PORTALS.items():
        pdfs = []
        for u in urls:
            html = curl_html(u)
            if not html:
                continue
            # Find all href="...pdf..."
            matches = re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', html, re.I)
            for m in matches:
                full = urljoin(u, m)
                if full not in pdfs:
                    pdfs.append(full)
        found_pdfs[ticker] = pdfs
        print(f"{ticker}: found {len(pdfs)} PDF links")
        for p in pdfs[:5]:
            print(f"   -> {p}")

    out_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "discovered_ir_pdfs.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(found_pdfs, f, indent=2)
