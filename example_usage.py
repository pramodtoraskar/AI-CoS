"""Example usage of AI-CoS."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from src.orchestrator import Orchestrator


def example_chat():
    """Example: Chat with AI-CoS."""
    print("=" * 60)
    print("Example: Chat with AI-CoS")
    print("=" * 60)
    
    orchestrator = Orchestrator()
    
    queries = [
        "What should I focus on today?",
        "Create a task: Review the new PR for feature X",
        "Add learning item: Complete UT AIML Module 3",
        "What are my pending tasks?"
    ]
    
    for query in queries:
        print(f"\n🤔 Query: {query}")
        print("-" * 60)
        response = orchestrator.route_query(query)
        
        for agent_name, result in response.get("results", {}).items():
            print(f"\n[{agent_name.upper()}]")
            if result.get("status") == "success":
                print("✅ Success")
                # Print key information
                if "plan" in result:
                    plan = result["plan"]
                    if isinstance(plan, dict) and "priorities" in plan:
                        print("Priorities:", plan["priorities"][:3])
            else:
                print(f"❌ Error: {result.get('error')}")
    
    orchestrator.close()


def example_morning_brief():
    """Example: Generate morning brief."""
    print("\n" + "=" * 60)
    print("Example: Morning Brief")
    print("=" * 60)
    
    orchestrator = Orchestrator()
    brief = orchestrator.get_morning_brief()
    
    print(f"\n📅 Date: {brief.get('date')}")
    print(f"⏰ Generated at: {brief.get('generated_at')}")
    
    if brief.get("planner"):
        print("\n🧭 Planner:")
        planner = brief["planner"]
        if planner.get("status") == "success":
            print("✅ Daily plan generated")
    
    if brief.get("jira"):
        print("\n📊 Jira:")
        jira = brief["jira"]
        if jira.get("status") == "success":
            print(f"✅ Found {jira.get('count', 0)} issues")
    
    orchestrator.close()


def example_reflection():
    """Example: Create daily reflection."""
    print("\n" + "=" * 60)
    print("Example: Daily Reflection")
    print("=" * 60)
    
    orchestrator = Orchestrator()
    result = orchestrator.agents["reflection"].execute("Create daily reflection")
    
    if result.get("status") == "success":
        reflection = result.get("reflection", {})
        if isinstance(reflection, dict):
            print("\n💭 Reflection:")
            if reflection.get("wins"):
                print("\n✅ What Went Well:")
                for win in reflection["wins"]:
                    print(f"  - {win}")
            if reflection.get("accomplishments"):
                print("\n🎯 Accomplishments:")
                for acc in reflection["accomplishments"]:
                    print(f"  - {acc}")
    
    orchestrator.close()


if __name__ == "__main__":
    print("🧠 AI-CoS Example Usage\n")
    
    try:
        example_chat()
        example_morning_brief()
        example_reflection()
        
        print("\n" + "=" * 60)
        print("✅ Examples completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("1. Set up your .env file with API keys")
        print("2. Installed all dependencies: pip install -r requirements.txt")
        import traceback
        traceback.print_exc()

