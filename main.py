"""Entry point — interactive CLI for the data intelligence system."""
from agents import orchestrator


def main():
    print("=== Data Intelligence System ===")
    print("Commands: 'monitor', a question, or 'quit'\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            break

        print()
        result = orchestrator.run(user_input)
        print(f"\n{result}\n")
        print("-" * 60)


if __name__ == "__main__":
    main()
