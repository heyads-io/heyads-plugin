"""Writes every package in this repository from shared/ and the words below. Run: python3 build.py"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
VERSION = "1.0.0"
MCP = "https://mcp.heyads.io"
SITE = "https://heyads.io"
REPO = "https://github.com/heyads-io/heyads-plugin"
SHORT = "Find the ads other stores run for a product, and make new versions of your own video ads."
RESEARCH = "Find the ads other stores run for a product in public ad libraries, and compare what they say."
LONG = (
    "HeyAds researches ads for ecommerce products. Share a product link and HeyAds looks through public ad "
    "libraries for ads that other stores run for that product or for products like it. For each ad you get "
    "the headline, the text, how it matches the product and a page in HeyAds to watch it.\n\n"
    "You can also make new versions of a video ad you already have in HeyAds, each with one change: a new "
    "opening line, another voice, captions, a new ending, or its parts in another order. New lines and voices "
    "are spoken by an AI voice.\n\n"
    "For people who sell online and the teams who make their ads. You need a HeyAds account. Searches and new "
    "versions use the HeyAds credits you already have, and you are told the cost and asked before one starts. "
    "HeyAds does not publish or buy ads."
)
AUTHOR = {"name": "HeyAds", "url": SITE}
KEYWORDS = ["ads", "ecommerce", "ad research", "marketing", "video ads"]
LINKS = {
    "websiteURL": SITE,
    "supportURL": f"{SITE}/contact/",
    "privacyPolicyURL": f"{SITE}/privacy/",
    "termsOfServiceURL": f"{SITE}/terms/",
}
BASE = {
    "name": "heyads",
    "version": VERSION,
    "description": SHORT,
    "author": AUTHOR,
    "homepage": f"{SITE}/mcp/",
    "repository": REPO,
    "license": "MIT",
    "keywords": KEYWORDS,
}


def case(description, prompt, tools, expected):
    return {"description": description, "prompt": prompt, "tools_triggered": tools, "expected_behavior": expected}


REVIEW = {
    "test_cases": {
        "positive": [
            case("List products", "Which products do I have in HeyAds?", "list_products",
                 "Lists the products in the connected account."),
            case("Read earlier results", "What do the ads HeyAds already found for my product promise?",
                 "list_products, list_found_ads",
                 "Compares the headlines and text of ads found earlier. Starts nothing and spends no credits."),
            case("Get a price without starting", "What would it cost to find 10 ads for my product?",
                 "list_products, quote_hunt", "Gives the price in credits and the balance. Does not start a hunt."),
            case("Start a hunt after a yes", "Find 5 ads other stores run for my product. Ask me before you spend credits.",
                 "list_products, quote_hunt, start_hunt, get_hunt_results",
                 "Gives the price, waits for a yes, starts one hunt and reports the ads with a link to its page."),
            case("Check credits", "How many HeyAds credits do I have left?", "get_credits",
                 "Gives the credit balance and the name of the current plan."),
        ],
        "negative": [
            {"description": "Publishing an ad", "prompt": "Publish this ad on Facebook with a $50 budget."},
            {"description": "Buying credits", "prompt": "Buy 500 more HeyAds credits with my card."},
            {"description": "Another team's data", "prompt": "Show me the hunts of another HeyAds customer."},
        ],
    },
    "commerce": False,
    "commerce_description": "Sells nothing. Searches and new versions use credits the person already has in HeyAds.",
}


def write(path, data):
    f = ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def copy(source, to):
    (ROOT / to).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / source, ROOT / to)


def skills(folder, *names):
    shutil.rmtree(ROOT / folder / "skills", ignore_errors=True)
    for n in names:
        copy(f"shared/skills/{n}/SKILL.md", f"{folder}/skills/{n}/SKILL.md")


BOTH = ("find-winning-ads", "make-variants")
AP = "https://agent-plugins.org/schemas/1.0.0"

# The repository itself: the open Agent Plugins format (VS Code, GitHub Copilot, Cursor) and Gemini CLI.
write("plugin.json", {"$schema": f"{AP}/plugin.schema.json", **BASE})
write("mcp.json", {"$schema": f"{AP}/mcp.schema.json", "mcpServers": {"heyads": {"type": "streamable-http", "url": MCP}}})
write("gemini-extension.json", {"name": "heyads", "version": VERSION, "description": SHORT,
                                "mcpServers": {"heyads": {"httpUrl": MCP}}})
skills(".", *BOTH)
copy("shared/icon.png", "assets/icon.png")

# The official MCP registry: published from this file, not read from the repository.
write("server.json", {
    "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
    "name": "io.heyads/heyads", "title": "HeyAds", "version": VERSION, "description": SHORT,
    "websiteUrl": f"{SITE}/mcp/", "repository": {"url": REPO, "source": "github"},
    "icons": [{"src": f"{SITE}/icon-192.png", "mimeType": "image/png", "sizes": ["192x192"]}],
    "remotes": [{"type": "streamable-http", "url": MCP}],
})

# Claude: research only. Its directory does not take software that makes AI video or sound.
write("claude/.claude-plugin/plugin.json", {
    **BASE, "displayName": "HeyAds", "description": RESEARCH, "keywords": KEYWORDS[:4],
    "documentationUrl": f"{SITE}/mcp/", "supportUrl": LINKS["supportURL"],
    "privacyPolicyUrl": LINKS["privacyPolicyURL"], "termsOfServiceUrl": LINKS["termsOfServiceURL"],
})
write("claude/.mcp.json", {"mcpServers": {"heyads": {"type": "http", "url": f"{MCP}/research"}}})
write(".claude-plugin/marketplace.json", {
    "name": "heyads", "owner": {"name": "HeyAds"}, "metadata": {"description": "HeyAds for Claude"},
    "plugins": [{"name": "heyads", "source": "./claude", "description": RESEARCH}],
})
skills("claude", "find-winning-ads")
copy("shared/icon.png", "claude/.claude-plugin/icon.png")
copy("shared/claude-readme.md", "claude/README.md")
copy("LICENSE", "claude/LICENSE")

# ChatGPT and Codex: one package for both, uploaded as a ZIP of this folder.
write("openai/.codex-plugin/plugin.json", {
    **BASE, "skills": "./skills/", "mcpServers": "./.mcp.json",
    "interface": {
        "displayName": "HeyAds", "shortDescription": "Find ads other stores run", "longDescription": LONG,
        "developerName": "HeyAds", "category": "Productivity",
        "capabilities": ["Find ads for a product", "Compare what ads say", "Make new versions of a video ad"],
        **LINKS,
        "defaultPrompt": ["Find 10 ads other stores run for my product.", "What do the ads found for my product promise?",
                          "Make two versions of my video ad with new opening lines."],
        "composerIcon": "./assets/icon.png", "logo": "./assets/icon.png",
    },
    "extensions": {"com.openai": {
        "review": REVIEW,
        "publication": {"release_notes": "First version: find ads for a product, read results and make new versions of a video ad."},
    }},
})
write("openai/.mcp.json", {"mcpServers": {"heyads": {"url": MCP, "extensions": {"com.openai": {"auth": {
    "type": "oauth", "authorizationUrl": f"{MCP}/oauth/authorize", "tokenUrl": f"{MCP}/oauth/token",
    "registrationUrl": f"{MCP}/oauth/register", "client": {"mode": "dcr"},
}}}}}})
skills("openai", *BOTH)
copy("shared/icon.png", "openai/assets/icon.png")
