#!/usr/bin/env python3
"""
Example usage of AI-First Browser API
Shows how Claude can interact with the browser programmatically
"""

import asyncio
import aiohttp
import json


async def main():
    """Example workflow using the AI browser"""
    base_url = "http://localhost:8080"

    async with aiohttp.ClientSession() as session:
        # Step 1: Navigate to a page
        print("1. Navigating to https://example.com...")
        async with session.post(
            f"{base_url}/navigate",
            json={"url": "https://example.com"}
        ) as resp:
            print(f"   Status: {resp.status}")
            data = await resp.json()
            print(f"   Response: {data}")

        # Step 2: Get snapshot
        print("\n2. Getting page snapshot...")
        async with session.get(f"{base_url}/snapshot") as resp:
            data = await resp.json()
            print(f"   Page title: {data.get('title')}")
            print(f"   Number of elements: {len(data.get('elements', {}))}")

            # Find first link
            elements = data.get('elements', {})
            if elements.get('children'):
                for child in elements['children'][:5]:  # First 5 children
                    if child.get('isLink'):
                        print(f"   Found link: {child.get('name')} (id: {child.get('id')})")

        # Step 3: Click on a link (if found)
        print("\n3. Clicking on link...")
        async with session.post(
            f"{base_url}/click",
            json={"elementId": "el-1"}
        ) as resp:
            print(f"   Status: {resp.status}")
            data = await resp.json()
            print(f"   Response: {data}")

        # Step 4: Fill a form (example)
        print("\n4. Filling form field...")
        async with session.post(
            f"{base_url}/fill",
            json={"elementId": "search-box", "value": "test query"}
        ) as resp:
            print(f"   Status: {resp.status}")

        # Step 5: Evaluate JavaScript
        print("\n5. Evaluating JavaScript...")
        async with session.post(
            f"{base_url}/evaluate",
            json={"script": "document.title"}
        ) as resp:
            data = await resp.json()
            print(f"   Document title: {data.get('result')}")


if __name__ == "__main__":
    asyncio.run(main())