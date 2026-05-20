"""
Flutter DOM Exposer
-------------------
Flutter web apps render via canvas by default, making them opaque to automation.
This script enables Flutter's accessibility/semantics layer via JavaScript,
which injects flt-semantics-placeholder elements into the DOM — making the
app inspectable and automatable.

Usage:
    python flutter_dom_expose.py --url https://your-flutter-app.com
"""

import asyncio
import argparse
import json
from pathlib import Path
from playwright.async_api import async_playwright


FLUTTER_SEMANTICS_JS = """
() => {
    // Method 1: Trigger via the Flutter engine's internal accessor
    if (window._flutter) {
        try {
            window._flutter.loader?.didCreateEngineInitializer?.({
                initializeEngine: async (config) => {}
            });
        } catch (e) {}
    }

    // Method 2: Dispatch a pointer event to wake up the semantics engine
    // Flutter enables semantics when it detects assistive technology
    const target = document.querySelector('flt-glass-pane') 
                || document.querySelector('flutter-view')
                || document.body;

    // Simulate a Tab key press — Flutter interprets this as a screen reader
    // interaction and enables the semantics/accessibility tree
    target.dispatchEvent(new KeyboardEvent('keydown', {
        key: 'Tab',
        code: 'Tab',
        keyCode: 9,
        bubbles: true,
        cancelable: true
    }));

    // Method 3: Directly call the enableDomTextMeasurement / semantics toggle
    // exposed on the Flutter engine object (Flutter 3.x+)
    try {
        const engineHost = document.querySelector('flt-scene-host') 
                        || document.querySelector('flt-glass-pane');
        if (engineHost && engineHost._flutterState) {
            engineHost._flutterState.semanticsEnabled = true;
        }
    } catch (e) {}

    return 'Semantics trigger dispatched';
}
"""


CAPTURE_DOM_JS = """
() => {
    // Collect all flt-semantics related elements
    const semanticsRoot = document.querySelector('flt-semantics-placeholder')
                       || document.querySelector('flt-semantics')
                       || document.querySelector('flt-glass-pane');

    if (!semanticsRoot) {
        return {
            found: false,
            message: 'No Flutter semantics elements found yet',
            allTags: [...new Set([...document.querySelectorAll('*')]
                .map(el => el.tagName.toLowerCase())
                .filter(t => t.startsWith('flt-')))]
        };
    }

    // Recursive function to serialize the semantics tree
    function serializeNode(node, depth = 0) {
        const attrs = {};
        for (const attr of node.attributes || []) {
            attrs[attr.name] = attr.value;
        }

        return {
            tag: node.tagName?.toLowerCase(),
            id: node.id || null,
            role: node.getAttribute?.('role') || null,
            ariaLabel: node.getAttribute?.('aria-label') || null,
            ariaLive: node.getAttribute?.('aria-live') || null,
            textContent: node.textContent?.trim().slice(0, 200) || null,
            attributes: attrs,
            boundingBox: node.getBoundingClientRect 
                ? (() => {
                    const r = node.getBoundingClientRect();
                    return { x: r.x, y: r.y, width: r.width, height: r.height };
                  })()
                : null,
            children: [...(node.children || [])].map(child => serializeNode(child, depth + 1))
        };
    }

    return {
        found: true,
        rootTag: semanticsRoot.tagName.toLowerCase(),
        tree: serializeNode(semanticsRoot),
        allFltTags: [...new Set([...document.querySelectorAll('*')]
            .map(el => el.tagName.toLowerCase())
            .filter(t => t.startsWith('flt-')))]
    };
}
"""


async def expose_flutter_dom(url: str, output_dir: Path, wait_seconds: int = 5):
    output_dir.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # headless=False helps Flutter initialize
        context = await browser.new_context(
            # Pretend to be a screen reader environment
            # Some Flutter builds check user agent or viewport
            viewport={"width": 1280, "height": 800},
        )

        page = await context.new_page()

        print(f"[*] Navigating to {url}")
        await page.goto(url, wait_until="networkidle", timeout=60_000)

        print(f"[*] Waiting {wait_seconds}s for Flutter engine to initialize...")
        await asyncio.sleep(wait_seconds)

        # --- Step 1: Trigger semantics layer ---
        print("[*] Injecting semantics trigger...")
        result = await page.evaluate(FLUTTER_SEMANTICS_JS)
        print(f"    JS result: {result}")

        # Wait for Flutter to react and inject the semantics DOM
        print("[*] Waiting for semantics DOM to populate...")
        try:
            await page.wait_for_selector(
                "flt-semantics-placeholder, flt-semantics",
                timeout=10_000
            )
            print("[+] Semantics elements detected in DOM")
        except Exception:
            print("[!] Timeout waiting for semantics elements — capturing whatever is available")

        await asyncio.sleep(2)  # extra settle time

        # --- Step 2: Capture the full outer HTML ---
        print("[*] Capturing full page HTML...")
        full_html = await page.content()
        html_path = output_dir / "flutter_page.html"
        html_path.write_text(full_html, encoding="utf-8")
        print(f"[+] Full HTML saved → {html_path}")

        # --- Step 3: Serialize the semantics tree to JSON ---
        print("[*] Serializing Flutter semantics tree...")
        dom_data = await page.evaluate(CAPTURE_DOM_JS)

        json_path = output_dir / "flutter_semantics_tree.json"
        json_path.write_text(json.dumps(dom_data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[+] Semantics tree saved → {json_path}")

        if dom_data.get("found"):
            print(f"[+] Root element: <{dom_data['rootTag']}>")
            print(f"[+] Flutter tags found: {dom_data.get('allFltTags', [])}")
        else:
            print(f"[!] {dom_data.get('message')}")
            print(f"    Flutter tags present: {dom_data.get('allTags', [])}")

        # --- Step 4: Screenshot for visual reference ---
        screenshot_path = output_dir / "flutter_screenshot.png"
        await page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"[+] Screenshot saved → {screenshot_path}")

        await browser.close()
        print("\n[✓] Done. Check the output folder:")
        print(f"    {output_dir.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Expose Flutter web app DOM via semantics layer")
    parser.add_argument("--url", required=True,default="https://traces.tdscpc.gov.in/auth/login/loginScreen",  help="URL of the Flutter web app")
    parser.add_argument(
        "--output", default="flutter_dom_output",
        help="Output directory for captured files (default: flutter_dom_output)"
    )
    parser.add_argument(
        "--wait", type=int, default=5,
        help="Seconds to wait for Flutter engine init (default: 5, increase for slow apps)"
    )
    args = parser.parse_args()

    asyncio.run(expose_flutter_dom(
        url=args.url,
        output_dir=Path(args.output),
        wait_seconds=args.wait
    ))


if __name__ == "__main__":
    main()
