"""
Demo test script for verifying Stage 2 functionality:

- Domain models

- Rules

- RepoStateStore

- AnomalyEngine



Run with:

    python tests/test_anomaly_engine_demo.py

"""



from datetime import datetime, timedelta

from services.anomaly_engine import AnomalyEngine

from services.repo_state_store import RepoStateStore



from domain.rules.push_time_rule import PushTimeRule

from domain.rules.hacker_team_rule import HackerTeamRule

from domain.rules.repo_lifetime_rule import RepoLifetimeRule



from domain.events import (

    PushEvent,

    TeamCreatedEvent,

    RepositoryCreatedEvent,

    RepositoryDeletedEvent

)





def run_demo():

    store = RepoStateStore()

    engine = AnomalyEngine([

        PushTimeRule(),

        HackerTeamRule(),

        RepoLifetimeRule(store)

    ])



    print("\n=== TEST 1: Push Between 14:00–16:00 ===")

    push_event = PushEvent(

        pusher="alice",

        repo_name="org/app",

        pushed_at=datetime(2025, 1, 1, 15, 10)  # 15:10 → suspicious

    )

    anomalies = engine.process_event(push_event)

    print("Result:", anomalies)



    print("\n=== TEST 2: Team 'hacker-team' Created ===")

    team_event = TeamCreatedEvent(

        team_name="hacker-team",

        created_at=datetime.now()

    )

    anomalies = engine.process_event(team_event)

    print("Result:", anomalies)



    print("\n=== TEST 3: Repo Created Then Deleted < 10 Minutes ===")

    repo_create = RepositoryCreatedEvent(

        repo_id=123,

        repo_name="temp-repo",

        created_at=datetime.now()

    )

    engine.process_event(repo_create)



    repo_delete = RepositoryDeletedEvent(

        repo_id=123,

        repo_name="temp-repo",

        deleted_at=datetime.now() + timedelta(minutes=5)

    )

    anomalies = engine.process_event(repo_delete)

    print("Result:", anomalies)



    print("\n=== TEST 4: Repo Deleted After Long Time (Not Suspicious) ===")

    repo_create = RepositoryCreatedEvent(

        repo_id=999,

        repo_name="old-repo",

        created_at=datetime.now() - timedelta(hours=1)

    )

    engine.process_event(repo_create)



    repo_delete = RepositoryDeletedEvent(

        repo_id=999,

        repo_name="old-repo",

        deleted_at=datetime.now()

    )

    anomalies = engine.process_event(repo_delete)

    print("Result:", anomalies)  # should be empty list





if __name__ == "__main__":

    run_demo()

