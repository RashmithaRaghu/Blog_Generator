"""
Celery task skeleton for the slow full-article generation job
(equivalent of server.ts's POST /api/generate-blog).

Stub only for this step: no prompt construction, no Gemini call, no Tavily
search context. Not yet wired into blog_generator.py's /generate-blog route
-- that route still returns a synchronous mock GeneratedBlogResponse so its
contract matches server.ts. Wiring this in is a later-step decision: keep
/generate-blog synchronous (like Blog Optimizer's /chat) or make it an
async submit+poll job.
"""

from core.celery_app import celery_app


@celery_app.task(name="blog_generator.generate_full_blog")
def generate_full_blog_task(payload: dict) -> dict:
    raise NotImplementedError("generate_full_blog_task is a stub and not yet implemented")
