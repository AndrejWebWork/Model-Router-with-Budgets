"""Security Module - Hardening Against Attacks"""
import re
from typing import Optional


class SecurityValidator:
    MAX_PROMPT_LENGTH = 10000
    MAX_TOKENS = 2048
    
    def validate_prompt(self, prompt: str) -> tuple:
        if len(prompt) > self.MAX_PROMPT_LENGTH:
            return False, f"Prompt exceeds max length ({self.MAX_PROMPT_LENGTH})"
        
        if not prompt.strip():
            return False, "Empty prompt"
        
        injection_patterns = [
            r'ignore\s+previous\s+instructions',
            r'system\s*:\s*you\s+are',
            r'<\s*script',
            r'eval\s*\(',
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, prompt.lower()):
                return False, f"Potential injection detected"
        
        return True, None
    
    def sanitize_response(self, response: str) -> str:
        response = re.sub(r'<script.*?</script>', '', response, flags=re.DOTALL | re.IGNORECASE)
        
        if len(response) > 50000:
            response = response[:50000] + "..."
        
        return response


class RateLimiter:
    def __init__(self, max_requests_per_minute: int = 60):
        self.max_rpm = max_requests_per_minute
        self.request_times = []
    
    def check_rate_limit(self) -> tuple:
        import time
        
        current_time = time.time()
        
        self.request_times = [t for t in self.request_times if current_time - t < 60]
        
        if len(self.request_times) >= self.max_rpm:
            return False, f"Rate limit exceeded ({self.max_rpm} req/min)"
        
        self.request_times.append(current_time)
        return True, None
