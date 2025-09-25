from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
import time
import hashlib
import random

app = FastAPI()

DOMAIN_POOL = [
    'https://webber-fluffy-invention.vercel.app',
    'https://cpanellupdate-2-3-1-zip-vigilant-gi.vercel.app',
    'https://neo-gp-fuzzy-dollop.vercel.app',
    'https://webmail-cpanel-update-2-3-1-zip.vercel.app',
    'https://securemail-general-update-3-3-1-zip.vercel.app'
]

# Load balancing strategies
class LoadBalancer:
    def __init__(self, domains):
        self.domains = domains
        self.round_robin_index = 0
    
    def round_robin(self):
        """Sequential rotation through domains"""
        domain = self.domains[self.round_robin_index]
        self.round_robin_index = (self.round_robin_index + 1) % len(self.domains)
        return domain
    
    def time_based(self, window_minutes=3):
        """Rotate domains based on time windows"""
        window_seconds = window_minutes * 60
        time_window = int(time.time() / window_seconds)
        return self.domains[time_window % len(self.domains)]
    
    def hash_based(self, email):
        """Consistent hashing - same email = same domain"""
        email_hash = int(hashlib.md5(email.encode()).hexdigest(), 16)
        return self.domains[email_hash % len(self.domains)]
    
    def random_distribution(self):
        """Random domain selection"""
        return random.choice(self.domains)

# Initialize load balancer
balancer = LoadBalancer(DOMAIN_POOL)

@app.get("/")
async def root():
    return RedirectResponse(url="/?web=example@email.com", status_code=302)

@app.get("/balance")
async def balance_traffic(web: str, strategy: str = "hash_based"):
    """
    Load balance traffic across domains
    Strategies: round_robin, time_based, hash_based, random
    """
    
    # Quick email validation
    if not web or '@' not in web or '.' not in web:
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    # Select strategy
    if strategy == "round_robin":
        target_domain = balancer.round_robin()
    elif strategy == "time_based":
        target_domain = balancer.time_based(window_minutes=5)
    elif strategy == "random":
        target_domain = balancer.random_distribution()
    else:  # hash_based (default)
        target_domain = balancer.hash_based(web)
    
    target_url = f"{target_domain}/?web={web}"
    return RedirectResponse(url=target_url, status_code=302)

# Catch-all route
@app.get("/{path:path}")
async def catch_all(path: str, web: str = None):
    if web and '@' in web and '.' in web:
        target_domain = balancer.hash_based(web)
        target_url = f"{target_domain}/?web={web}"
        return RedirectResponse(url=target_url, status_code=302)
    
    return {"error": "Add ?web=email@example.com"}

# Vercel requirement
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
