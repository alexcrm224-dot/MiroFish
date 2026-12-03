"""Offline trial smoke check: 16 agents and 10 rounds, no LLM API calls.
Run with the backend virtualenv and CPU-only torch installed.
Downloads MiniLM on first use; prints the process peak RSS on Linux.
"""
import asyncio, csv, tempfile, resource, sqlite3
from pathlib import Path
import oasis
import importlib.util
spec = importlib.util.spec_from_file_location("trial_runner", str(Path(__file__).with_name("run_twitter_simulation.py")))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
from camel.models import ModelFactory
from camel.types import ModelPlatformType

def memory(label):
    print(label, 'peak MiB:', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), flush=True)

async def main():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)
        with (path/'profiles.csv').open('w') as f:
            writer = csv.DictWriter(f, fieldnames=['username','description','user_char'])
            writer.writeheader()
            for i in range(16):
                writer.writerow(dict(username=f'customer_{i}', description='Chicago driver concerned about towing fees', user_char='An ordinary driver comparing towing and repair fees. '*300))
        model = ModelFactory.create(model_platform=ModelPlatformType.OPENAI, model_type='gpt-4.1-mini', api_key='unused-no-api-calls')
        graph = await oasis.generate_twitter_agent_graph(str(path/'profiles.csv'), model=model, available_actions=[oasis.ActionType.CREATE_POST])
        memory('16 profiles')
        platform = runner.LowMemoryTwitterPlatform(db_path=str(path/'trial.db'), recsys_type='twitter', refresh_rec_post_count=2, max_rec_post_len=2, following_post_count=3)
        env = oasis.make(agent_graph=graph, platform=platform, database_path=platform.db_path, semaphore=30)
        await env.reset()
        try:
            memory('environment reset')
            agents = graph.get_agents()
            for round_num in range(10):
                await env.step({agent: oasis.ManualAction(action_type=oasis.ActionType.CREATE_POST, action_args={'content': f'Round {round_num}: Are repair and towing fees separate? Customer {i}'}) for i,agent in agents})
            memory('10 rounds / 160 manual posts')
            rows = sqlite3.connect(platform.db_path).execute('SELECT COUNT(*) FROM post').fetchone()[0]
            assert rows == 160, rows
            invalid = sqlite3.connect(platform.db_path).execute("SELECT COUNT(*) FROM rec r JOIN post p ON r.post_id=p.post_id WHERE r.user_id=p.user_id").fetchone()[0]
            assert invalid == 0, invalid
            assert platform.db.execute('SELECT COUNT(*) FROM rec').fetchone()[0] == 32
            print('PASS: 16 agents, 10 rounds, 160 posts; no LLM requests', flush=True)
        finally:
            await env.close()
asyncio.run(main())
