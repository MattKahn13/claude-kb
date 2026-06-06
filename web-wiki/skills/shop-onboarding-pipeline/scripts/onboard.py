"""
onboard.py
----------
Full 6-step shop-onboarding pipeline. Wraps the 4-step data-collection
pipeline in `main.py` and orchestrates the LLM-in-loop steps (ethos, dissection,
competitor research, technical schematic, Lovable brief assembly).

Steps:
  0. Setup       -- make/verify client dir tree, copy intake templates
  1. Data collect -- email + scrape products + combine JSON (via main.run, no upload yet)
  2. Site dissect -- run site_dissector.py against the Etsy shop URL
  3. Client ethos -- pause for human + Claude chat → drop client_ethos.md into intake/
  4. Competitor research -- open Gemini web Deep Research → drop competitor-research.md
  5. Technical schematic -- pause for human + Claude chat → drop technical-schematic.md
  6. Lovable brief -- assemble the build brief from all four intake artifacts + combined.json
  7. (optional) Upload to mockup generator and fire Lovable

Usage:
    python onboard.py <EtsyShopName> --client-dir <path-to-clients/<slug>>
    python onboard.py <EtsyShopName> --client-dir <...> --interactive
    python onboard.py <EtsyShopName> --client-dir <...> --resume-from 3
    python onboard.py <EtsyShopName> --client-dir <...> --skip-upload

`--interactive` pauses between every step for human review.
Without it, scriptable steps run end-to-end; LLM-driven steps still pause
because they require a human-in-loop browser session.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, handlers=[logging.StreamHandler()])
log = logging.getLogger("onboard")

SCRIPTS_DIR = Path(__file__).resolve().parent

STEP_NAMES = {
    1: "data-collect",
    2: "site-dissect",
    3: "client-ethos",
    4: "competitor-research",
    5: "technical-schematic",
    6: "lovable-brief",
    7: "upload-and-fire",
}


# ── Helpers ───────────────────────────────────────────────────────────────────
def slugify(name: str) -> str:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s


def banner(title: str) -> None:
    line = "=" * 70
    log.info("")
    log.info(line)
    log.info(title)
    log.info(line)


def pause(prompt: str, interactive: bool) -> None:
    if not interactive:
        return
    log.info("")
    log.info(f">>> {prompt}")
    input(">>> Press Enter to continue, Ctrl+C to abort... ")


def confirm_exists(path: Path, what: str) -> bool:
    if path.exists() and path.stat().st_size > 0:
        log.info(f"  ✓ {what}: {path}")
        return True
    log.warning(f"  ✗ {what} not found at {path}")
    return False


def find_template_dir(client_dir: Path) -> Optional[Path]:
    """Walk up to find sibling `_template/` dir under `clients/`."""
    for parent in [client_dir.parent, client_dir.parent.parent]:
        cand = parent / "_template"
        if cand.is_dir():
            return cand
    return None


def copy_templates(client_dir: Path) -> None:
    tmpl = find_template_dir(client_dir)
    if not tmpl:
        log.warning("  No _template/ found near client dir -- skipping template copy.")
        return
    for sub in ("intake", "lovable", "deliverables", "wiki"):
        src = tmpl / sub
        dst = client_dir / sub
        if not src.exists():
            continue
        dst.mkdir(parents=True, exist_ok=True)
        for item in src.rglob("*"):
            if item.is_dir():
                (dst / item.relative_to(src)).mkdir(parents=True, exist_ok=True)
                continue
            target = dst / item.relative_to(src)
            if target.exists():
                continue  # never overwrite existing client work
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
    log.info(f"  ✓ Templates copied from {tmpl}")


def ensure_client_tree(client_dir: Path) -> None:
    for sub in ("intake", "intake/dissection", "lovable/briefs", "deliverables", "wiki"):
        (client_dir / sub).mkdir(parents=True, exist_ok=True)
    ops = client_dir / "ops.md"
    if not ops.exists():
        ops.write_text(f"# Ops log\n\nCreated by onboard.py at {time.strftime('%Y-%m-%d %H:%M:%S')}\n", encoding="utf-8")
    log.info(f"  ✓ Client tree ready at {client_dir}")


# ── Steps ─────────────────────────────────────────────────────────────────────
def step_0_setup(shop: str, client_dir: Path, interactive: bool) -> None:
    banner(f"STEP 0 -- Setup client dir for {shop}")
    ensure_client_tree(client_dir)
    copy_templates(client_dir)
    pause("Templates copied. Edit intake/ files if you want to seed them before scraping.", interactive)


def step_1_data_collect(shop: str, client_dir: Path, interactive: bool, chrome_major: Optional[int]) -> Path:
    """Run main.py's email + scrape + combine, leaving combined JSON in the client dir."""
    banner(f"STEP 1 -- Data collection (email + product scrape)")
    work_dir = client_dir / "intake" / "scrape"
    work_dir.mkdir(parents=True, exist_ok=True)

    # Run main.py with --skip-upload so we don't fire Lovable yet.
    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "main.py"),
        shop,
        "--skip-upload",
    ]
    if chrome_major:
        cmd += ["--chrome-major", str(chrome_major)]
    log.info(f"  Running: {' '.join(cmd)} (cwd={work_dir})")
    subprocess.check_call(cmd, cwd=str(work_dir))

    combined = work_dir / f"{shop}.json"
    confirm_exists(combined, "Combined product catalog")
    confirm_exists(work_dir / f"{shop}_email.json", "Email lookup result")
    pause("Review the scraped products. Edit combined.json or product_photos/ if needed.", interactive)
    return combined


def step_2_site_dissect(shop: str, client_dir: Path, interactive: bool, url: Optional[str]) -> None:
    banner("STEP 2 -- Site dissection")
    target = url or f"https://www.etsy.com/shop/{shop}"
    out_dir = client_dir / "intake" / "dissection"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(SCRIPTS_DIR / "site_dissector.py"), target, "--output", str(out_dir)]
    log.info(f"  Running: {' '.join(cmd)}")
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as e:
        log.warning(f"  site_dissector exited non-zero ({e.returncode}). Continuing -- partial output may still be usable.")
    pause("Review intake/dissection/brand_report.md and curate the color palette / typography / logos.", interactive)


def step_3_client_ethos(client_dir: Path, interactive: bool) -> None:
    banner("STEP 3 -- Client ethos (LLM-in-loop)")
    target = client_dir / "intake" / "client-ethos.md"
    log.info("")
    log.info("  This step is human-in-loop. Recommended flow:")
    log.info("  1. Open Claude (https://claude.ai)")
    log.info("  2. Use the prompt template at clients/_template/intake/client-ethos.template.md")
    log.info("  3. Feed it: founder intake notes + dissection brand_report.md + sample product descriptions")
    log.info("  4. Save the result to:")
    log.info(f"       {target}")
    log.info("")
    if interactive or not target.exists() or target.stat().st_size < 200:
        input(">>> Press Enter once client-ethos.md is saved... ")
    confirm_exists(target, "Client ethos artifact")


def step_4_competitor_research(client_dir: Path, interactive: bool) -> None:
    banner("STEP 4 -- Competitor research (Gemini Deep Research, web)")
    target = client_dir / "intake" / "competitor-research.md"
    log.info("")
    log.info("  This step uses Gemini's *web* Deep Research (not the API -- visual context matters).")
    log.info("  Recommended flow:")
    log.info("  1. Open https://gemini.google.com → switch to Deep Research")
    log.info("  2. Use the prompt template at clients/_template/intake/competitor-research.template.md")
    log.info("  3. Seed with: vertical + 3-5 named competitors + the client_ethos.md summary")
    log.info("  4. Let it run (5-15 min). Export the report.")
    log.info("  5. Save the result to:")
    log.info(f"       {target}")
    log.info("")
    log.info("  See wiki/primitives/llm-deep-research-loop.md for the looping pattern when one pass isn't enough.")
    log.info("")
    if interactive or not target.exists() or target.stat().st_size < 200:
        input(">>> Press Enter once competitor-research.md is saved... ")
    confirm_exists(target, "Competitor research artifact")


def step_5_technical_schematic(client_dir: Path, interactive: bool) -> None:
    banner("STEP 5 -- Technical schematic")
    target = client_dir / "intake" / "technical-schematic.md"
    log.info("")
    log.info("  Open Claude. Feed it: client-ethos.md + competitor-research.md + dissection/brand_report.md.")
    log.info("  Use the prompt template at clients/_template/intake/technical-schematic.template.md.")
    log.info(f"  Save the result to: {target}")
    log.info("")
    if interactive or not target.exists() or target.stat().st_size < 200:
        input(">>> Press Enter once technical-schematic.md is saved... ")
    confirm_exists(target, "Technical schematic artifact")


def step_6_lovable_brief(shop: str, client_dir: Path, interactive: bool) -> Path:
    banner("STEP 6 -- Assemble Lovable build brief")
    date = time.strftime("%Y-%m-%d")
    brief_path = client_dir / "lovable" / "briefs" / f"{date}-build-v1.md"
    brief_path.parent.mkdir(parents=True, exist_ok=True)

    tmpl = find_template_dir(client_dir)
    brief_template = tmpl / "lovable" / "briefs" / "build-brief.template.md" if tmpl else None

    intake = client_dir / "intake"
    facts = {
        "shop": shop,
        "date": date,
        "client_ethos": (intake / "client-ethos.md").read_text(encoding="utf-8") if (intake / "client-ethos.md").exists() else "",
        "dissection": (intake / "dissection" / "brand_report.md").read_text(encoding="utf-8") if (intake / "dissection" / "brand_report.md").exists() else "",
        "competitors": (intake / "competitor-research.md").read_text(encoding="utf-8") if (intake / "competitor-research.md").exists() else "",
        "schematic": (intake / "technical-schematic.md").read_text(encoding="utf-8") if (intake / "technical-schematic.md").exists() else "",
    }

    if brief_template and brief_template.exists():
        body = brief_template.read_text(encoding="utf-8")
        # Lightweight slot fill -- replace {{slot}} markers with raw artifact content.
        # Synthesis (turning four long markdown files into one tight brief) is the human's job;
        # this just collates everything into one document for them to edit.
        body = body.replace("{{SHOP_NAME}}", shop).replace("{{DATE}}", date)
        body = body.replace("{{CLIENT_ETHOS}}", facts["client_ethos"] or "_(missing -- fill in intake/client-ethos.md first)_")
        body = body.replace("{{DISSECTION}}", facts["dissection"] or "_(missing)_")
        body = body.replace("{{COMPETITOR_RESEARCH}}", facts["competitors"] or "_(missing)_")
        body = body.replace("{{TECHNICAL_SCHEMATIC}}", facts["schematic"] or "_(missing)_")
    else:
        body = (
            f"# Lovable Build Brief -- {shop}\n\n_Date: {date}_\n\n"
            "_(No template found at _template/lovable/briefs/build-brief.template.md. "
            "Raw artifacts inlined below -- edit into a polished brief before pasting into Lovable.)_\n\n"
            f"## Client ethos\n\n{facts['client_ethos']}\n\n"
            f"## Site dissection\n\n{facts['dissection']}\n\n"
            f"## Competitor research\n\n{facts['competitors']}\n\n"
            f"## Technical schematic\n\n{facts['schematic']}\n"
        )
    brief_path.write_text(body, encoding="utf-8")
    log.info(f"  ✓ Draft brief written to {brief_path}")
    log.info("")
    log.info("  EDIT THIS FILE before running step 7. Synthesize the four intake artifacts into")
    log.info("  one tight Lovable brief -- site architecture, design system, page-by-page sections,")
    log.info("  product data hooks. Reference clients/aliana-by-design/lovable/briefs/ for tone.")
    log.info("")
    if interactive:
        input(">>> Press Enter once the brief is polished... ")
    return brief_path


def step_7_upload_and_fire(shop: str, client_dir: Path, combined_json: Optional[Path], brief_path: Path, interactive: bool, chrome_major: Optional[int]) -> None:
    banner("STEP 7 -- Upload to mockup generator")
    if not combined_json or not combined_json.exists():
        # Try standard location
        guess = client_dir / "intake" / "scrape" / f"{shop}.json"
        if guess.exists():
            combined_json = guess
    if not combined_json or not combined_json.exists():
        log.error("  No combined product JSON found -- cannot upload. Run step 1 first.")
        return

    log.info(f"  Combined JSON: {combined_json}")
    log.info(f"  Brief:         {brief_path}")
    pause("Open the brief, copy the prompt body into Lovable manually if not auto-firing.", interactive)

    # Use the existing mockup_uploader.upload_json which needs a driver; reuse main.py's upload step.
    cmd = [sys.executable, str(SCRIPTS_DIR / "main.py"), shop, "--skip-email", "--no-resume"]
    if chrome_major:
        cmd += ["--chrome-major", str(chrome_major)]
    # main.py expects the combined JSON in cwd / products/ structure. Instead, call uploader directly:
    log.info("  Driving mockup generator upload via mockup_uploader…")
    try:
        sys.path.insert(0, str(SCRIPTS_DIR))
        import undetected_chromedriver as uc  # type: ignore
        from mockup_uploader import upload_json  # type: ignore
        opts = uc.ChromeOptions()
        opts.add_argument("--start-maximized")
        driver = uc.Chrome(options=opts, version_main=chrome_major or 146)
        try:
            ok = upload_json(driver, str(combined_json))
            log.info(f"  Upload {'succeeded' if ok else 'failed'}.")
        finally:
            driver.quit()
    except Exception as e:
        log.error(f"  Upload step crashed: {e}")
        log.info("  Fall back to manual: open the mockup generator's /internal page and upload the JSON yourself.")


# ── Main ──────────────────────────────────────────────────────────────────────
def run(shop: str, client_dir: Path, interactive: bool, resume_from: int, chrome_major: Optional[int], skip_upload: bool, dissect_url: Optional[str]) -> None:
    client_dir = client_dir.expanduser().resolve()
    log.info(f"Onboarding shop={shop} → client_dir={client_dir}")
    log.info(f"interactive={interactive} resume_from={resume_from} skip_upload={skip_upload}")

    if resume_from <= 0:
        step_0_setup(shop, client_dir, interactive)

    combined: Optional[Path] = None
    if resume_from <= 1:
        combined = step_1_data_collect(shop, client_dir, interactive, chrome_major)
    if resume_from <= 2:
        step_2_site_dissect(shop, client_dir, interactive, dissect_url)
    if resume_from <= 3:
        step_3_client_ethos(client_dir, interactive)
    if resume_from <= 4:
        step_4_competitor_research(client_dir, interactive)
    if resume_from <= 5:
        step_5_technical_schematic(client_dir, interactive)

    brief_path = step_6_lovable_brief(shop, client_dir, interactive)

    if not skip_upload:
        step_7_upload_and_fire(shop, client_dir, combined, brief_path, interactive, chrome_major)

    banner("ALL DONE")
    log.info(f"Client dir: {client_dir}")
    log.info(f"Brief:      {brief_path}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Full shop-onboarding pipeline.")
    p.add_argument("shop_name", help="Etsy shop name (case-sensitive, as in etsy.com/shop/<name>).")
    p.add_argument("--client-dir", required=True, help="Path to clients/<slug>/ in a sibling agency KB.")
    p.add_argument("--interactive", action="store_true", help="Pause for review between every step.")
    p.add_argument("--resume-from", type=int, default=0, help="Step number to resume from (0-7).")
    p.add_argument("--chrome-major", type=int, default=None, help="Pin Chrome major version.")
    p.add_argument("--skip-upload", action="store_true", help="Skip the final mockup generator upload.")
    p.add_argument("--dissect-url", default=None, help="URL for site_dissector (defaults to etsy.com/shop/<shop>).")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run(
        shop=args.shop_name,
        client_dir=Path(args.client_dir),
        interactive=args.interactive,
        resume_from=args.resume_from,
        chrome_major=args.chrome_major,
        skip_upload=args.skip_upload,
        dissect_url=args.dissect_url,
    )
