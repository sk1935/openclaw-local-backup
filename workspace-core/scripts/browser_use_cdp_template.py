import asyncio
from browser_use import Agent, Browser, ChatOpenAI

async def main():
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key="<YOUR_API_KEY>",
        base_url="https://api.openai.com/v1",
    )

    browser = Browser(cdp_url="http://127.0.0.1:9222")

    task = """
1. 打开 https://x.com/home
2. 搜索关键词: OpenClaw
3. 提取前10条结果的作者、时间、正文
4. 输出为结构化列表
"""

    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
        use_vision=True,
        max_steps=25,
    )

    result = await agent.run()
    print(result)

asyncio.run(main())
