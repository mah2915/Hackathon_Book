"""
Quiz Seeding Script
Populate the database with sample quizzes and questions for each chapter.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from sqlalchemy import select, delete
from src.config.database import async_session_maker, engine, Base
from src.models.chapter import Chapter
from src.models.quiz import Quiz
from src.models.question import Question


# Quiz data for each chapter (keyed by chapter slug)
QUIZ_DATA = {
    "foundations-of-physical-ai": {
        "title": "Foundations of Physical AI Quiz",
        "description": "Test your understanding of Physical AI fundamentals",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "What distinguishes Physical AI from traditional AI?",
                "options": [
                    "Physical AI only uses neural networks",
                    "Physical AI interacts directly with the physical environment through sensors and actuators",
                    "Physical AI is faster than traditional AI",
                    "Physical AI doesn't require training data"
                ],
                "correct_answer": 1,
                "explanation": "Physical AI is characterized by its ability to interact with the real world through sensors (perception) and actuators (action), unlike traditional AI that works purely with digital data."
            },
            {
                "question_text": "What is the 'embodiment hypothesis' in Physical AI?",
                "options": [
                    "Robots must look like humans to be intelligent",
                    "Intelligence is shaped by the physical body and its interaction with the environment",
                    "AI systems must have a physical form",
                    "Embodiment is optional for intelligent behavior"
                ],
                "correct_answer": 1,
                "explanation": "The embodiment hypothesis suggests that intelligence emerges from the interaction between computation (brain), physical structure (body), and environmental context."
            },
            {
                "question_text": "Which of the following is a key challenge in Physical AI systems?",
                "options": [
                    "Having too much computing power",
                    "Working with perfectly accurate sensors",
                    "Operating in real-time with uncertain information",
                    "Having unlimited energy"
                ],
                "correct_answer": 2,
                "explanation": "Physical AI must make decisions in real-time while dealing with noisy sensor data and unpredictable environments, which is a fundamental challenge."
            },
            {
                "question_text": "What is sensorimotor integration?",
                "options": [
                    "A type of robot motor",
                    "The tight coupling between sensing and acting in robots",
                    "A programming language for robots",
                    "A method for charging robot batteries"
                ],
                "correct_answer": 1,
                "explanation": "Sensorimotor integration refers to the close coordination between sensing (perception) and motor actions, including sensor fusion, state estimation, and closed-loop control."
            },
            {
                "question_text": "Which is an example of Physical AI in everyday life?",
                "options": [
                    "A weather prediction app",
                    "A spam filter in your email",
                    "A robot vacuum that navigates your home",
                    "A video recommendation algorithm"
                ],
                "correct_answer": 2,
                "explanation": "A robot vacuum is a Physical AI system because it uses sensors to perceive its environment and actuators to move and clean in the physical world."
            }
        ]
    },
    "humanoid-robot-anatomy": {
        "title": "Humanoid Robot Anatomy Quiz",
        "description": "Test your knowledge of humanoid robot components and systems",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "What are 'degrees of freedom' (DoF) in robotics?",
                "options": [
                    "The number of batteries a robot has",
                    "The number of independent movements a robot can make",
                    "The speed at which a robot can move",
                    "The weight a robot can lift"
                ],
                "correct_answer": 1,
                "explanation": "Degrees of freedom refer to the number of independent parameters that define a robot's configuration - essentially how many different ways it can move."
            },
            {
                "question_text": "What is a Series Elastic Actuator (SEA)?",
                "options": [
                    "A motor that runs on electricity from the sea",
                    "An actuator with a spring between the motor and load",
                    "A type of hydraulic pump",
                    "A sensor for measuring force"
                ],
                "correct_answer": 1,
                "explanation": "SEAs include a spring element between the motor and output, enabling force sensing, shock absorption, and safer human interaction."
            },
            {
                "question_text": "Why are hydraulic actuators sometimes used in humanoid robots?",
                "options": [
                    "They are the cheapest option",
                    "They provide very high power density",
                    "They are the quietest option",
                    "They don't require maintenance"
                ],
                "correct_answer": 1,
                "explanation": "Hydraulic systems offer very high power density (force relative to size), which is why they're used in robots like Boston Dynamics Atlas for dynamic movements."
            },
            {
                "question_text": "What type of sensor helps a robot know the exact position of its joints?",
                "options": [
                    "Camera",
                    "Encoder",
                    "LIDAR",
                    "Microphone"
                ],
                "correct_answer": 1,
                "explanation": "Encoders measure the rotation of joints, providing precise position feedback essential for accurate robot movement control."
            },
            {
                "question_text": "What is a typical runtime for a battery-powered humanoid robot during active use?",
                "options": [
                    "10-20 minutes",
                    "1-2 hours",
                    "8-10 hours",
                    "24 hours"
                ],
                "correct_answer": 1,
                "explanation": "Most humanoid robots run for 1-2 hours on battery power during active use, as walking and manipulation consume significant energy (200-500W)."
            }
        ]
    },
    "perception-and-sensing": {
        "title": "Perception and Sensing Quiz",
        "description": "Test your understanding of robot perception systems",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "What does LIDAR stand for and what does it do?",
                "options": [
                    "Light Detection and Ranging - measures distance using laser beams",
                    "Linear Detection and Recognition - identifies objects",
                    "Luminous Imaging Detection and Recording - takes pictures",
                    "Laser Imaging Display and Rendering - creates 3D models"
                ],
                "correct_answer": 0,
                "explanation": "LIDAR (Light Detection and Ranging) measures distances by timing how long laser pulses take to reflect back, creating detailed 3D point clouds of the environment."
            },
            {
                "question_text": "What is sensor fusion?",
                "options": [
                    "Melting sensors together",
                    "Using only one sensor at a time",
                    "Combining information from multiple sensors for more reliable perception",
                    "A type of camera lens"
                ],
                "correct_answer": 2,
                "explanation": "Sensor fusion combines data from multiple sensors (cameras, LIDAR, etc.) to create more accurate and reliable perception than any single sensor alone."
            },
            {
                "question_text": "What is SLAM in robotics?",
                "options": [
                    "A fast movement technique",
                    "Simultaneous Localization and Mapping",
                    "Sensor Linking and Measurement",
                    "System Lag and Memory"
                ],
                "correct_answer": 1,
                "explanation": "SLAM (Simultaneous Localization and Mapping) allows robots to build a map of an unknown environment while simultaneously tracking their own location within it."
            },
            {
                "question_text": "What is the purpose of a Kalman Filter in robot perception?",
                "options": [
                    "To clean camera lenses",
                    "To filter out dust from sensors",
                    "To optimally estimate state by combining predictions with noisy measurements",
                    "To reduce power consumption"
                ],
                "correct_answer": 2,
                "explanation": "The Kalman Filter is an algorithm that combines predictions about the robot's state with noisy sensor measurements to produce optimal state estimates."
            },
            {
                "question_text": "What is a depth camera?",
                "options": [
                    "A camera that takes very detailed photos",
                    "A camera that can measure how far away objects are",
                    "A camera that works underwater",
                    "A camera with multiple lenses"
                ],
                "correct_answer": 1,
                "explanation": "Depth cameras (like Intel RealSense or Azure Kinect) measure the distance to objects in the scene, providing 3D information beyond regular 2D images."
            }
        ]
    },
    "motion-planning-and-control": {
        "title": "Motion Planning and Control Quiz",
        "description": "Test your knowledge of robot motion planning algorithms",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "What is Configuration Space (C-space)?",
                "options": [
                    "The physical space where a robot operates",
                    "The space of all possible robot configurations (positions and joint angles)",
                    "The memory space in a robot's computer",
                    "The area where the robot is configured by technicians"
                ],
                "correct_answer": 1,
                "explanation": "Configuration space represents all possible states a robot can be in, defined by its position, orientation, and joint angles. It simplifies planning by treating the robot as a point."
            },
            {
                "question_text": "What does the RRT algorithm do?",
                "options": [
                    "Controls robot temperature",
                    "Rapidly explores configuration space to find paths by building a tree structure",
                    "Measures robot speed",
                    "Resets robot positions"
                ],
                "correct_answer": 1,
                "explanation": "RRT (Rapidly-exploring Random Trees) is a sampling-based planning algorithm that builds a tree by randomly sampling configurations and extending toward them."
            },
            {
                "question_text": "What is PID control?",
                "options": [
                    "A robot identification system",
                    "A feedback control method using Proportional, Integral, and Derivative terms",
                    "A programming language",
                    "A type of sensor"
                ],
                "correct_answer": 1,
                "explanation": "PID control is a classic feedback control method that calculates corrections based on the error (P), accumulated error over time (I), and rate of error change (D)."
            },
            {
                "question_text": "What is the Zero Moment Point (ZMP) used for?",
                "options": [
                    "Measuring robot weight",
                    "Ensuring stable bipedal walking",
                    "Calculating battery life",
                    "Detecting obstacles"
                ],
                "correct_answer": 1,
                "explanation": "ZMP is a concept used in bipedal walking - if the ZMP stays within the support polygon (area under the feet), the robot remains dynamically stable."
            },
            {
                "question_text": "What is Model Predictive Control (MPC)?",
                "options": [
                    "A method to predict when robots will fail",
                    "A control approach that optimizes actions over a future time horizon",
                    "A way to model robot appearance",
                    "A prediction market for robotics"
                ],
                "correct_answer": 1,
                "explanation": "MPC predicts future states and optimizes control actions over a time horizon, re-planning at each step. It naturally handles constraints and is widely used in robotics."
            }
        ]
    },
    "human-robot-interaction": {
        "title": "Human-Robot Interaction Quiz",
        "description": "Test your understanding of HRI principles",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "What is the 'uncanny valley' in robotics?",
                "options": [
                    "A geographic location where robots are built",
                    "The unsettling feeling caused by robots that look almost but not quite human",
                    "A programming technique",
                    "A type of robot movement"
                ],
                "correct_answer": 1,
                "explanation": "The uncanny valley refers to the phenomenon where robots or animations that look almost human but not quite can create feelings of unease or revulsion."
            },
            {
                "question_text": "What is a 'cobot'?",
                "options": [
                    "A robot that makes coffee",
                    "A collaborative robot designed to work safely alongside humans",
                    "A coding robot",
                    "A communication robot"
                ],
                "correct_answer": 1,
                "explanation": "Cobots (collaborative robots) are designed to work in close proximity to humans with safety features like force limiting and speed monitoring."
            },
            {
                "question_text": "According to ISO safety standards, what is 'power and force limiting'?",
                "options": [
                    "Limiting how much electricity a robot uses",
                    "Restricting robot working hours",
                    "Limiting the maximum force a robot can apply to prevent injury",
                    "Limiting the number of robots in a workspace"
                ],
                "correct_answer": 2,
                "explanation": "Power and force limiting is a safety strategy where robots are designed to limit their maximum contact force to safe levels, reducing injury risk during collisions."
            },
            {
                "question_text": "What is 'proxemics' in the context of HRI?",
                "options": [
                    "Robot proximity sensors",
                    "The study of appropriate social distances between humans and robots",
                    "A type of robot movement",
                    "Proximity-based charging"
                ],
                "correct_answer": 1,
                "explanation": "Proxemics studies how humans use personal space. In HRI, robots should respect social distance norms (intimate, personal, social, public zones) for comfortable interaction."
            },
            {
                "question_text": "What factors contribute to building trust between humans and robots?",
                "options": [
                    "Making robots as human-like as possible",
                    "Reliability, transparency, competence, and predictability",
                    "Making robots move very fast",
                    "Using expensive materials"
                ],
                "correct_answer": 1,
                "explanation": "Trust is built through consistent reliable performance, transparent communication of intentions, demonstrated competence, and predictable behavior."
            }
        ]
    },
    "applications-and-future": {
        "title": "Applications and Future Directions Quiz",
        "description": "Test your knowledge of robotics applications and trends",
        "passing_score": 70,
        "questions": [
            {
                "question_text": "Which company's humanoid robot is known for dynamic movements like parkour?",
                "options": [
                    "Tesla",
                    "Boston Dynamics",
                    "Amazon",
                    "Apple"
                ],
                "correct_answer": 1,
                "explanation": "Boston Dynamics' Atlas robot is famous for its highly dynamic movements including running, jumping, and even backflips and parkour maneuvers."
            },
            {
                "question_text": "What are Vision-Language-Action (VLA) models?",
                "options": [
                    "Cameras with voice control",
                    "AI models that combine visual perception, language understanding, and action generation",
                    "Virtual reality systems",
                    "Video editing software"
                ],
                "correct_answer": 1,
                "explanation": "VLA models (like RT-2, PaLM-E) combine visual perception with language understanding to generate robot actions, enabling natural language task specification."
            },
            {
                "question_text": "What is 'sim-to-real transfer' in robotics?",
                "options": [
                    "Transferring simulations between computers",
                    "Training robots in simulation and deploying learned behaviors to real robots",
                    "Converting real robots to simulations",
                    "A type of robot teleportation"
                ],
                "correct_answer": 1,
                "explanation": "Sim-to-real transfer involves training robot policies in simulation (which is faster and safer) and then transferring the learned behaviors to physical robots."
            },
            {
                "question_text": "What is a major challenge preventing widespread humanoid robot deployment?",
                "options": [
                    "Robots are too smart",
                    "Cost, reliability, and dexterity limitations",
                    "There are too many robots already",
                    "Robots don't need electricity"
                ],
                "correct_answer": 1,
                "explanation": "Key challenges include high costs ($50K-500K), reliability for continuous operation, and achieving human-level dexterity for manipulation tasks."
            },
            {
                "question_text": "How many robots does Amazon reportedly use in its warehouses?",
                "options": [
                    "About 1,000",
                    "About 50,000",
                    "Over 500,000",
                    "Over 5 million"
                ],
                "correct_answer": 2,
                "explanation": "Amazon uses over 500,000 robots in its fulfillment centers for tasks like moving shelves, picking, packing, and transporting goods."
            }
        ]
    }
}


async def seed_quizzes(clear_existing: bool = False):
    """
    Seed the database with quizzes and questions.

    Args:
        clear_existing: If True, delete existing quizzes first
    """
    async with async_session_maker() as session:
        if clear_existing:
            # Delete existing questions first (due to FK), then quizzes
            await session.execute(delete(Question))
            await session.execute(delete(Quiz))
            await session.commit()
            print("Cleared existing quizzes and questions")

        # Get all chapters
        result = await session.execute(select(Chapter))
        chapters = result.scalars().all()
        chapter_map = {ch.slug: ch for ch in chapters}

        if not chapters:
            print("No chapters found! Please run seed_chapters.py first.")
            return

        created_quizzes = 0
        created_questions = 0
        skipped = 0

        for chapter_slug, quiz_data in QUIZ_DATA.items():
            if chapter_slug not in chapter_map:
                print(f"  Skipping {chapter_slug} - chapter not found")
                skipped += 1
                continue

            chapter = chapter_map[chapter_slug]

            # Check if quiz already exists
            existing_quiz = await session.execute(
                select(Quiz).where(Quiz.chapter_id == chapter.id)
            )
            if existing_quiz.scalar_one_or_none():
                print(f"  Skipping {chapter_slug} - quiz already exists")
                skipped += 1
                continue

            # Create quiz
            quiz = Quiz(
                chapter_id=chapter.id,
                title=quiz_data["title"],
                description=quiz_data["description"],
                question_count=len(quiz_data["questions"]),
                passing_score=quiz_data["passing_score"],
            )
            session.add(quiz)
            await session.flush()  # Get quiz ID

            # Create questions
            for order, q_data in enumerate(quiz_data["questions"], start=1):
                question = Question(
                    quiz_id=quiz.id,
                    order=order,
                    question_text=q_data["question_text"],
                    options=q_data["options"],
                    correct_answer=q_data["correct_answer"],
                    explanation=q_data["explanation"],
                )
                session.add(question)
                created_questions += 1

            created_quizzes += 1
            print(f"  Created quiz for: {chapter.title}")

        await session.commit()
        print()
        print(f"Seeding complete:")
        print(f"  Quizzes created: {created_quizzes}")
        print(f"  Questions created: {created_questions}")
        print(f"  Skipped: {skipped}")


async def main():
    """Main entry point for seeding quizzes."""
    import argparse

    parser = argparse.ArgumentParser(description="Seed quizzes into database")
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing quizzes before seeding",
    )
    args = parser.parse_args()

    print("=" * 50)
    print("Quiz Seeding Script")
    print("=" * 50)
    print()

    # Create tables if they don't exist
    from src.config.database import engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await seed_quizzes(clear_existing=args.clear)

    print()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
