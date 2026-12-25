

LESSONS = {
    # ==================================================
    # BEGINNER LEVEL
    # ==================================================
    "Beginner": [

        # --------------------------------------------------
        # MODULE 1
        # --------------------------------------------------
        {
            "id": "beginner_1",
            "title": "Introduction to Prompt Engineering",
            "description": (
                "Understand Prompt Engineering, how AI models "
                "interpret instructions and why prompt quality matters."
            ),
            "objectives": [
                "Define Prompt Engineering.",
                "Understand how AI models interpret prompts.",
                "Explain why prompt precision matters.",
                "Identify the limitations of language models.",
            ],
            "sections": [
                {
                    "title": "1. What Is Prompt Engineering?",
                    "content": """
Prompt Engineering is the process of designing, structuring
and improving instructions given to an AI model to obtain
useful and relevant responses.

A prompt is the input or instruction we provide to an AI
system. It can be a question, a command, a description,
or a combination of these elements.

The quality of the prompt influences the quality of the
generated response.

Prompt Engineering is not about finding magic words.
It is about clearly describing what we need so that the
AI can understand the task and respond appropriately.
""",
                },
                {
                    "title": "2. How Does an AI Model Interpret a Prompt?",
                    "content": """
A Large Language Model (LLM) generates a response
progressively, one token at a time.

Its response depends on the information available in
its context, including:

- Instructions provided by the user.
- Context and background information.
- Documents and data.
- Examples included in the prompt.
- Previous messages in the conversation.

The model does not automatically know our intentions,
our audience or our expectations.

These details must be included in the prompt whenever
they are important to the task.
""",
                },
                {
                    "title": "3. Why Does Precision Matter?",
                    "content": """
An unclear prompt often produces a generic response.

Consider this request:

"Explain sensors."

The AI does not know which type of sensor to explain,
who the explanation is for, or how detailed it should be.

A more precise prompt would be:

"Explain how a temperature sensor works to a beginner.
Use simple language and include one practical example."

The second prompt provides a clearer task, an audience
and an expected level of explanation.

The more relevant information we provide, the easier
it becomes for the model to produce an appropriate answer.
""",
                },
                {
                    "title": "4. Understanding the Limitations of AI",
                    "content": """
Even a well-written prompt cannot guarantee a perfect answer.

AI-generated responses may contain:

- Incorrect or invented information.
- Missing or incomplete details.
- Biased interpretations.
- Inconsistent answers.

A convincing answer is not necessarily a correct answer.

Important information, calculations, names and references
should always be checked against reliable sources.

Prompt Engineering helps improve responses, but it does
not eliminate the need for human judgment and verification.
""",
                },
            ],
            "activity": {
                "title": "Improve a Vague Prompt",
                "instruction": (
                    "Compare the two prompts below. Identify which "
                    "one provides clearer instructions and explain why."
                ),
                "weak_prompt": "Explain sensors.",
                "improved_prompt": (
                    "Explain how a temperature sensor works to a beginner. "
                    "Use simple language and include one practical example."
                ),
            },
            "quiz": [
                {
                    "question": "What is Prompt Engineering?",
                    "options": [
                        "The process of designing and improving instructions for AI",
                        "The process of programming an AI model from scratch",
                        "The process of collecting training data",
                        "The process of installing an AI application",
                    ],
                    "answer": 0,
                    "explanation": (
                        "Prompt Engineering focuses on designing and "
                        "improving instructions to guide AI responses."
                    ),
                },
                {
                    "question": "What information can influence an LLM response?",
                    "options": [
                        "Only the last sentence of the prompt",
                        "Instructions, context, documents and previous messages",
                        "Only the user's name",
                        "Only the model's training date",
                    ],
                    "answer": 1,
                    "explanation": (
                        "An LLM uses the information available in its "
                        "context, including instructions, documents, "
                        "examples and previous turns."
                    ),
                },
                {
                    "question": "Why should AI-generated information be verified?",
                    "options": [
                        "AI responses are always incomplete",
                        "AI cannot understand any instructions",
                        "AI can generate plausible but incorrect information",
                        "Verification makes prompts longer",
                    ],
                    "answer": 2,
                    "explanation": (
                        "AI models can produce hallucinations, errors "
                        "or incomplete information. Important results "
                        "must be checked."
                    ),
                },
            ],
            "source": (
                "French course PDF, page 3; "
                "English course PDF, pages 1–2"
            ),
        },

        # --------------------------------------------------
        # MODULE 2
        # --------------------------------------------------
        {
            "id": "beginner_2",
            "title": "Building an Effective Prompt",
            "description": (
                "Learn how to structure clear instructions "
                "that match a specific objective."
            ),
            "objectives": [
                "Identify the main components of an effective prompt.",
                "Understand role, context, task and format.",
                "Define constraints and expected results.",
                "Build a structured prompt.",
            ],
            "sections": [
                {
                    "title": "1. The Four Pillars of an Effective Prompt",
                    "content": """
An effective prompt can be structured around four main elements:

ROLE: Who should the AI act as?
It defines the expertise or perspective expected.

CONTEXT: What is the situation?
It provides the background, audience and purpose.

TASK: What exactly should the AI do?
It describes the main action using clear instructions.

FORMAT: What should the answer look like?
It specifies the expected structure, length and presentation.

These four elements help the model understand what is expected.
""",
                },
                {
                    "title": "2. Understanding Each Component",
                    "content": """
Consider the following example:

ROLE:
You are a science teacher.

CONTEXT:
Your audience is high-school students preparing for an exam.

TASK:
Explain how vaccines train the immune system.

FORMAT:
Write approximately 250 words, divided into three short
sections. Include one analogy and avoid technical jargon.

Each component provides different information.

The role defines the perspective.
The context explains the situation.
The task identifies the action.
The format determines the expected output.
""",
                },
                {
                    "title": "3. Adding Constraints and Success Criteria",
                    "content": """
Constraints define the boundaries of the response.

They can specify:

- Maximum or minimum length.
- Tone and writing style.
- Information that must be included.
- Information that must not be invented.
- The target audience.
- What to do when information is missing.

Success criteria explain how the final answer will be judged.

For example:

"Use only the information provided.
Do not invent missing facts.
Keep the answer under 150 words.
Include a clear conclusion."

These instructions make the expected result more precise.
""",
                },
                {
                    "title": "4. A Reusable Prompt Template",
                    "content": """
You can use this template to structure more advanced prompts:

ROLE:
[Expertise and point of view]

CONTEXT:
[Situation, audience and purpose]

INPUT:
[Documents or data]

TASK:
[One main action]

CONSTRAINTS:
[Scope, tone, length and limitations]

FORMAT:
[Expected structure]

CRITERIA:
[How the answer will be evaluated]

Not every prompt needs all seven components.
Use only the elements that are useful for the task.
""",
                },
            ],
            "activity": {
                "title": "Build Your First Structured Prompt",
                "instruction": (
                    "Improve the following vague request by adding "
                    "a role, context, task and format."
                ),
                "weak_prompt": "Make me a study plan.",
                "example_solution": """
ROLE: You are an academic study coach.

CONTEXT: I am a university student preparing for three exams
in two weeks. I can study three hours per day.

TASK: Create a realistic revision schedule.

FORMAT: Present the schedule in a table with the day,
subject, activity and duration.

CONSTRAINTS: Include short breaks and revision sessions.
Do not schedule more than three hours of study per day.
""",
            },
            "quiz": [
                {
                    "question": "Which component explains the audience and purpose?",
                    "options": [
                        "Role",
                        "Context",
                        "Format",
                        "Task",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Context describes the situation, audience "
                        "and purpose of the request."
                    ),
                },
                {
                    "question": "Which component specifies the expected output structure?",
                    "options": [
                        "Format",
                        "Role",
                        "Context",
                        "Input",
                    ],
                    "answer": 0,
                    "explanation": (
                        "Format specifies how the answer should be presented."
                    ),
                },
                {
                    "question": "Does every prompt need all seven template components?",
                    "options": [
                        "Yes, without exception",
                        "No, only the useful components are needed",
                        "Only advanced prompts need them",
                        "Only long prompts need them",
                    ],
                    "answer": 1,
                    "explanation": (
                        "A simple question does not need a complex template. "
                        "Use the components that help the task."
                    ),
                },
            ],
            "source": (
                "French course PDF, pages 4–5; "
                "English course PDF, pages 3–4"
            ),
        },

        # --------------------------------------------------
        # MODULE 3
        # --------------------------------------------------
        {
            "id": "beginner_3",
            "title": "Prompt Engineering Best Practices",
            "description": (
                "Discover how to write explicit, understandable "
                "and verifiable instructions."
            ),
            "objectives": [
                "Write explicit and observable instructions.",
                "Separate instructions from input data.",
                "Handle missing information.",
                "Avoid ambiguous or contradictory requests.",
                "Define clear success criteria.",
            ],
            "sections": [
                {
                    "title": "1. Be Clear and Specific",
                    "content": """
A good prompt uses explicit instructions.

Avoid vague expressions such as:

"Make it better."
"Give me a good answer."
"Explain everything."

Instead, describe observable expectations.

For example:

"Rewrite the paragraph in a professional tone.
Keep the original meaning and limit the answer to 100 words."

The model should be able to understand exactly
what it needs to produce.
""",
                },
                {
                    "title": "2. Explain Why and Prefer Positive Instructions",
                    "content": """
Explaining the purpose of a constraint can improve the result.

Instead of:

"Keep it short."

Try:

"Keep it short because the message will be read on a phone."

Positive instructions can also be more useful than
instructions that only describe what to avoid.

Instead of:

"Do not use bullet points."

Try:

"Write in short, flowing paragraphs."

This tells the model what it should do.
""",
                },
                {
                    "title": "3. Separate Instructions from Data",
                    "content": """
When providing documents or other input data,
make a clear distinction between the instructions
and the information to be processed.

For example:

<report>
Paste the report here.
</report>

Then provide the task after the document.

Clear delimiters help the model identify the boundaries
of the supplied information.

For long documents, placing the document before the
question can also be useful.
""",
                },
                {
                    "title": "4. Handle Missing Information",
                    "content": """
A model may try to complete missing information
with plausible but invented details.

You can explicitly allow uncertainty.

For example:

"If information is missing, write 'Not specified'.
Do not guess or invent facts."

This is particularly important when working with reports,
data, references or professional documents.

A good prompt should define what the model must do
when it does not have enough information.
""",
                },
                {
                    "title": "5. Define What a Successful Answer Looks Like",
                    "content": """
Success criteria describe the expected quality of the answer.

For example, a summary should:

- Preserve the main ideas.
- Include the most important findings.
- Avoid adding unsupported information.
- Use the requested format.
- Identify missing information.

Clear criteria make it easier to evaluate
whether the generated response meets the objective.
""",
                },
            ],
            "activity": {
                "title": "Identify Prompt Weaknesses",
                "instruction": (
                    "Analyze the following prompt. Identify at least "
                    "three weaknesses and rewrite it using clearer "
                    "instructions."
                ),
                "weak_prompt": (
                    "Read this report and tell me everything important. "
                    "Make it good and don't make it too long."
                ),
                "example_solution": (
                    "Summarize the report for a university student. "
                    "Identify the three main findings, the key figures "
                    "and the main conclusion. Use short paragraphs and "
                    "a maximum of 200 words. If information is missing, "
                    "write 'Not specified'. Use only the report."
                ),
            },
            "quiz": [
                {
                    "question": "Why should we use clear delimiters around input documents?",
                    "options": [
                        "To make the prompt look longer",
                        "To distinguish input data from instructions",
                        "To prevent every possible AI error",
                        "To change the model's training data",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Delimiters help distinguish the supplied content "
                        "from the instructions."
                    ),
                },
                {
                    "question": "What should a model do when information is missing?",
                    "options": [
                        "Invent a plausible answer",
                        "Ignore the missing information",
                        "Flag the missing information instead of guessing",
                        "Always refuse the entire task",
                    ],
                    "answer": 2,
                    "explanation": (
                        "A prompt can explicitly ask the model to identify "
                        "missing information rather than invent details."
                    ),
                },
                {
                    "question": "Which instruction is more observable?",
                    "options": [
                        "Make the answer excellent",
                        "Write a 150-word summary with three main findings",
                        "Make it interesting",
                        "Give me something useful",
                    ],
                    "answer": 1,
                    "explanation": (
                        "It specifies a measurable length and a concrete "
                        "number of findings."
                    ),
                },
            ],
            "source": (
                "French course PDF, page 6; "
                "English course PDF, pages 3–4"
            ),
        },

        # --------------------------------------------------
        # MODULE 4
        # --------------------------------------------------
        {
            "id": "beginner_4",
            "title": "Practical Applications",
            "description": (
                "Apply Prompt Engineering to real-world tasks "
                "such as writing, summarization and data analysis."
            ),
            "objectives": [
                "Use AI to write and improve text.",
                "Summarize documents effectively.",
                "Generate and organize ideas.",
                "Analyze simple datasets.",
                "Distinguish data from assumptions.",
            ],
            "sections": [
                {
                    "title": "1. Writing and Improving Text",
                    "content": """
AI can help transform notes into clear and structured text.

A useful writing prompt should specify:

- The target audience.
- The purpose of the text.
- The writing style.
- The maximum length.
- The information that must remain factual.

Example:

"You are a communications coach.
Turn these notes into a LinkedIn post for recruiters.
Use first person, keep it under 120 words and do not
invent achievements or results."
""",
                },
                {
                    "title": "2. Summarizing Documents",
                    "content": """
AI can summarize long documents for readers
who need specific information.

A useful summary prompt can request:

1. The main conclusion.
2. The three most important findings.
3. Risks and open questions.
4. Information that is missing.

For very long documents, summarize each section first,
then combine the results into a final summary.

Always check important numbers, names and quotations
against the original document.
""",
                },
                {
                    "title": "3. Brainstorming and Generating Ideas",
                    "content": """
Brainstorming can be divided into two phases.

PHASE 1: DIVERGE

Generate a variety of ideas without ranking them too early.

PHASE 2: CONVERGE

Evaluate the ideas using explicit criteria.

For example, ideas can be evaluated according to:

- Expected impact.
- Cost.
- Ease of implementation.
- Possible risks.

Separating idea generation from evaluation
helps avoid premature filtering.
""",
                },
                {
                    "title": "4. Analyzing Simple Data",
                    "content": """
AI can assist with basic data analysis.

For example, consider these monthly online sales:

January: 120
February: 135
March: 150
April: 160
May: 155
June: 180

The total is 900 units.

The percentage change from January to June is:

((180 - 120) / 120) × 100 = 50%

The data shows that online sales increased.

However, the data alone does not explain why
sales increased.

We must distinguish observed results from hypotheses
about their causes.
""",
                },
            ],
            "activity": {
                "title": "Create a Practical Prompt",
                "instruction": (
                    "Choose one real task from your studies or daily life. "
                    "Write a prompt specifying the context, task, "
                    "constraints and expected format."
                ),
                "example_solution": (
                    "You are a study assistant. Create a revision plan "
                    "for a university student preparing for an exam. "
                    "Organize the plan into a table with topics, "
                    "activities and estimated study time. "
                    "Include short breaks."
                ),
            },
            "quiz": [
                {
                    "question": "Why should a document summary use only the supplied document?",
                    "options": [
                        "To avoid adding unsupported information",
                        "To make the summary longer",
                        "To prevent the model from reading the document",
                        "To remove all conclusions",
                    ],
                    "answer": 0,
                    "explanation": (
                        "Using only the document helps preserve fidelity "
                        "and avoid unsupported claims."
                    ),
                },
                {
                    "question": "Why separate brainstorming into two phases?",
                    "options": [
                        "To reduce the number of ideas",
                        "To avoid evaluating any ideas",
                        "To separate idea generation from evaluation",
                        "To make every idea equally expensive",
                    ],
                    "answer": 2,
                    "explanation": (
                        "Generating ideas first and evaluating them later "
                        "prevents premature filtering."
                    ),
                },
                {
                    "question": "What can we conclude from an increase in online sales?",
                    "options": [
                        "Customers definitely moved from physical stores",
                        "Online sales increased, but the cause is not established",
                        "The company has doubled its profits",
                        "All customers prefer online shopping",
                    ],
                    "answer": 1,
                    "explanation": (
                        "The data shows an increase in online sales, "
                        "but it does not prove why the increase happened."
                    ),
                },
            ],
            "source": (
                "French course PDF, pages 11–14; "
                "English course PDF, pages 7–8"
            ),
        },
    ],

    # ==================================================
    # ADVANCED LEVEL
    # ==================================================
    "Advanced": [

        # --------------------------------------------------
        # MODULE 1
        # --------------------------------------------------
        {
            "id": "advanced_1",
            "title": "Iteration and Optimization",
            "description": (
                "Improve prompts progressively through experimentation, "
                "observation and targeted adjustments."
            ),
            "objectives": [
                "Understand the iterative process.",
                "Analyze generated responses.",
                "Identify weaknesses in prompts.",
                "Change one important element at a time.",
                "Evaluate improvements through retesting.",
            ],
            "sections": [
                {
                    "title": "1. Treat Prompting as an Experiment",
                    "content": """
The first prompt should be considered a hypothesis,
not necessarily a final solution.

Prompt optimization follows an iterative cycle:

1. Draft the prompt.
2. Run the prompt.
3. Observe the response.
4. Diagnose the weaknesses.
5. Adjust the instructions.
6. Retest the prompt.

Each iteration should aim to solve an identified problem.

The objective is to improve the result progressively
rather than rewriting everything without a clear reason.
""",
                },
                {
                    "title": "2. Change One Important Element at a Time",
                    "content": """
When improving a prompt, change one important element
at a time.

If several elements change simultaneously,
it becomes difficult to understand which change
caused the improvement.

Example:

Version 1:
"Summarize this meeting."

Version 2:
"Summarize this meeting and list the decisions."

Version 3:
"Create a table with decisions, actions and owners."

Version 4:
"If an owner is not specified, write 'Not specified'."

Each version addresses a weakness observed
in the previous result.
""",
                },
                {
                    "title": "3. Use Targeted Feedback",
                    "content": """
General feedback such as "Try again" does not explain
what should be improved.

Targeted feedback identifies a specific problem.

Example:

"The second paragraph assumes the reader knows
what an API is.

Rewrite only that paragraph using an everyday analogy.
Keep the rest unchanged."

This gives the model a precise correction task
while preserving the parts that already work.
""",
                },
                {
                    "title": "4. Self-Critique and Verification",
                    "content": """
You can ask the model to evaluate its own draft.

For example:

"Check your draft against the criteria.
List the weaknesses, then produce a corrected version."

This can help identify problems and improve consistency.

However, self-critique does not guarantee correctness.

Important facts, calculations and conclusions
must still be verified independently.
""",
                },
            ],
            "activity": {
                "title": "Optimize a Prompt",
                "instruction": (
                    "Start with a vague prompt. Run it, identify one "
                    "weakness, modify one important element and test "
                    "the new version. Repeat the process at least twice."
                ),
                "starting_prompt": "Summarize this meeting.",
                "expected_improvements": [
                    "Identify decisions.",
                    "List action items.",
                    "Include responsible owners.",
                    "Mark missing deadlines as 'Not specified'.",
                ],
            },
            "quiz": [
                {
                    "question": "Why should we change one major element at a time?",
                    "options": [
                        "To make the prompt longer",
                        "To identify which change caused the improvement",
                        "To prevent the model from generating answers",
                        "To avoid evaluating the result",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Changing one important element at a time helps "
                        "attribute the observed effect to its cause."
                    ),
                },
                {
                    "question": "Which feedback is more useful?",
                    "options": [
                        "Try again",
                        "Make it better",
                        "Rewrite the second paragraph using a simple analogy",
                        "Give me another answer",
                    ],
                    "answer": 2,
                    "explanation": (
                        "Targeted feedback identifies the exact problem "
                        "and the requested correction."
                    ),
                },
                {
                    "question": "Does AI self-critique replace human verification?",
                    "options": [
                        "Yes, always",
                        "Only for long prompts",
                        "No, important results still need verification",
                        "Yes, if the prompt is detailed",
                    ],
                    "answer": 2,
                    "explanation": (
                        "Self-critique can help improve a response, "
                        "but it does not prove that the result is correct."
                    ),
                },
            ],
            "source": (
                "French course PDF, page 7; "
                "English course PDF, page 5"
            ),
        },

        # --------------------------------------------------
        # MODULE 2
        # --------------------------------------------------
        {
            "id": "advanced_2",
            "title": "Few-Shot Prompting",
            "description": (
                "Guide AI models using examples to produce "
                "more consistent and structured responses."
            ),
            "objectives": [
                "Distinguish zero-shot, one-shot and few-shot prompting.",
                "Construct relevant examples.",
                "Use examples for classification tasks.",
                "Avoid biased or repetitive examples.",
                "Define what the model should imitate.",
            ],
            "sections": [
                {
                    "title": "1. What Is Few-Shot Prompting?",
                    "content": """
Few-shot prompting is a technique that provides examples
inside a prompt to guide the model's response.

There are three common approaches:

ZERO-SHOT:
The model receives instructions without examples.

ONE-SHOT:
The model receives one example.

FEW-SHOT:
The model receives several examples.

Examples are particularly useful when the desired
tone, format or classification rules are difficult
to describe using instructions alone.
""",
                },
                {
                    "title": "2. Learning from Examples",
                    "content": """
Consider a customer message classification task.

Example 1:
Message: "I was charged twice this month."
Output: BILLING | high

Example 2:
Message: "How do I change my profile photo?"
Output: ACCOUNT | low

Example 3:
Message: "The app crashes whenever I open a file."
Output: TECHNICAL | high

New message:
"My invoice shows the wrong company address."

The model can use the examples to infer the expected
classification format and apply the same pattern
to the new message.
""",
                },
                {
                    "title": "3. Designing Effective Examples",
                    "content": """
Good examples should be:

- Diverse: include different types of cases.
- Consistent: use the same output format.
- Representative: cover the possible categories.
- Balanced: avoid over-representing one label.
- Relevant: match the task being performed.

Including ambiguous or edge cases can help reveal
how the model handles difficult situations.
""",
                },
                {
                    "title": "4. Define What Should Be Imitated",
                    "content": """
Examples can guide different aspects of a response.

You should specify what the model must imitate:

- Output format.
- Tone and writing style.
- Classification labels.
- Structure of the response.

You should also clarify what must not be copied,
such as the exact wording or unrelated topics.

Examples guide the model, but their quality
directly affects the usefulness of the result.
""",
                },
            ],
            "activity": {
                "title": "Build a Few-Shot Classifier",
                "instruction": (
                    "Create a prompt that classifies customer messages "
                    "into BILLING, TECHNICAL, ACCOUNT or OTHER. "
                    "Provide at least three examples, then test it "
                    "on a new message."
                ),
                "example": """
Classify each message as CATEGORY | URGENCY.

Example:
Message: "I was charged twice."
Output: BILLING | high

Example:
Message: "I cannot change my password."
Output: ACCOUNT | medium

Example:
Message: "The application crashes when opening a file."
Output: TECHNICAL | high

New message:
"My invoice contains the wrong company address."
""",
            },
            "quiz": [
                {
                    "question": "What distinguishes zero-shot from few-shot prompting?",
                    "options": [
                        "Zero-shot uses several examples",
                        "Few-shot uses several examples, while zero-shot uses none",
                        "Both require exactly one example",
                        "Few-shot does not use instructions",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Zero-shot prompting provides instructions without "
                        "examples, while few-shot provides several examples."
                    ),
                },
                {
                    "question": "Why should few-shot examples use a consistent format?",
                    "options": [
                        "The model can follow the expected output pattern",
                        "It makes examples impossible to understand",
                        "It removes the need for instructions",
                        "It guarantees perfect accuracy",
                    ],
                    "answer": 0,
                    "explanation": (
                        "Consistent examples make the expected structure "
                        "easier for the model to reproduce."
                    ),
                },
                {
                    "question": "Why should examples include diverse cases?",
                    "options": [
                        "To make the prompt longer",
                        "To avoid showing only one type of situation",
                        "To remove all classification labels",
                        "To prevent the model from using context",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Diverse examples help represent different cases "
                        "and reduce the risk of an overly narrow pattern."
                    ),
                },
            ],
            "source": (
                "French course PDF, pages 7–8; "
                "English course PDF, pages 5–6"
            ),
        },

        # --------------------------------------------------
        # MODULE 3
        # --------------------------------------------------
        {
            "id": "advanced_3",
            "title": "Task Decomposition",
            "description": (
                "Break complex tasks into smaller, structured "
                "and verifiable steps."
            ),
            "objectives": [
                "Identify the subtasks of a complex problem.",
                "Build a chain of prompts.",
                "Define intermediate checkpoints.",
                "Verify intermediate outputs.",
                "Organize multi-stage tasks.",
            ],
            "sections": [
                {
                    "title": "1. Why Decompose Complex Tasks?",
                    "content": """
A complex request may combine several different activities.

For example:

"Analyze our market and write a strategy."

This request includes research, analysis, comparison,
decision-making and writing.

Asking the model to perform everything at once
can make it difficult to inspect the intermediate results.

Task decomposition divides the problem into smaller
steps that can be evaluated separately.
""",
                },
                {
                    "title": "2. Prompt Chaining",
                    "content": """
Prompt chaining is a technique in which the output
of one step becomes the input for the next step.

Example: preparing a strategic recommendation.

STEP 1 — EXTRACT
Extract facts from source documents.

Checkpoint:
Can every fact be traced to its source?

STEP 2 — ANALYZE
Identify patterns, risks and unknowns.

Checkpoint:
Are facts separated from assumptions?

STEP 3 — GENERATE
Propose several possible solutions.

Checkpoint:
Are the options meaningfully different?

STEP 4 — EVALUATE
Compare options using agreed criteria.

Checkpoint:
Are the criteria and weights justified?

STEP 5 — DRAFT
Write the final recommendation.

Checkpoint:
Does the recommendation match the analysis?
""",
                },
                {
                    "title": "3. Plan Before Execution",
                    "content": """
Before asking the model to execute a complex task,
you can first ask it to prepare a plan.

Example:

"Organize a one-day student conference for 120 people
with a budget of 2,000 EUR.

Do not write the plan yet.

First list:
- The required subtasks.
- Their dependencies.
- The questions you need me to answer.

Wait for my reply."

This approach allows the user to inspect and validate
the plan before execution begins.
""",
                },
                {
                    "title": "4. Reasoning and Verification",
                    "content": """
For multi-step problems, request a structured result
that includes:

- Assumptions.
- Key steps.
- Final result.
- An independent check.

A written explanation is not proof that a result
is correct.

Important calculations, assumptions and conclusions
must be verified.

Clear objectives and verification criteria are often
more useful than relying on a generic instruction
such as "think step by step".
""",
                },
            ],
            "activity": {
                "title": "Build a Prompt Chain",
                "instruction": (
                    "Design a three-step prompt chain to transform "
                    "a ten-page course into a revision kit. "
                    "For each step, define the input, output "
                    "and one quality checkpoint."
                ),
                "steps": [
                    "Extract the key concepts from the course.",
                    "Create ten questions of increasing difficulty.",
                    "Audit every answer against the original course text.",
                ],
            },
            "quiz": [
                {
                    "question": "What is prompt chaining?",
                    "options": [
                        "Repeating the same prompt several times",
                        "Using outputs from earlier steps as inputs for later steps",
                        "Combining several unrelated questions",
                        "Removing intermediate results",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Prompt chaining connects several tasks so that "
                        "the output of one step can be used in the next."
                    ),
                },
                {
                    "question": "What is the benefit of intermediate checkpoints?",
                    "options": [
                        "They make the task impossible to complete",
                        "They allow intermediate outputs to be inspected and corrected",
                        "They eliminate the need for input data",
                        "They guarantee that every assumption is true",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Intermediate checkpoints make it possible "
                        "to inspect and correct results before continuing."
                    ),
                },
                {
                    "question": "What should be verified in a multi-step problem?",
                    "options": [
                        "Only the final wording",
                        "Only the prompt length",
                        "Assumptions, intermediate results and final conclusions",
                        "Nothing if the answer is detailed",
                    ],
                    "answer": 2,
                    "explanation": (
                        "Important assumptions, intermediate outputs "
                        "and final results should all be checked."
                    ),
                },
            ],
            "source": (
                "French course PDF, page 9; "
                "English course PDF, page 6"
            ),
        },

        # --------------------------------------------------
        # MODULE 4
        # --------------------------------------------------
        {
            "id": "advanced_4",
            "title": "Combining and Evaluating Techniques",
            "description": (
                "Combine prompting techniques and evaluate "
                "the reliability, quality and security of AI outputs."
            ),
            "objectives": [
                "Combine multiple prompting techniques.",
                "Evaluate responses using explicit criteria.",
                "Build representative test cases.",
                "Identify reliability and security risks.",
                "Design a reusable prompt assistant.",
            ],
            "sections": [
                {
                    "title": "1. Combining Prompting Techniques",
                    "content": """
Different techniques can be combined to solve
more demanding tasks.

For example, a complex document analysis task may use:

- Role and context to define the perspective.
- Few-shot examples to demonstrate the expected format.
- Task decomposition to organize the work into stages.
- Iteration to improve the instructions.
- Verification criteria to evaluate the result.

The techniques should be selected according to
the objective and complexity of the task.

A simple request does not necessarily require
a complex combination of methods.
""",
                },
                {
                    "title": "2. Evaluate Outputs with a Rubric",
                    "content": """
A rubric provides explicit criteria for evaluating
the quality of generated responses.

Four useful criteria are:

ACCURACY:
Are the facts correct and verified?

RELEVANCE:
Does the response answer the real question?

CONSTRAINTS:
Does it respect the instructions?

CLARITY:
Is the response understandable and usable?

Each criterion can be scored from 1 to 5.

A clear evaluation rubric makes it easier
to compare different prompt versions.
""",
                },
                {
                    "title": "3. Build a Test Set",
                    "content": """
A reusable prompt should be tested on different cases.

A small test set should include:

- Typical cases.
- Edge cases.
- Missing information.
- Ambiguous inputs.
- Hostile or unexpected inputs.

Run the same tests after each important modification.

This helps detect regressions: a change that improves
one example may make another example worse.
""",
                },
                {
                    "title": "4. Reliability, Security and Responsible Use",
                    "content": """
AI systems have limitations and can create risks.

HALLUCINATIONS:
Models may generate plausible but false facts or references.
Check important information against primary sources.

PRIVACY:
Do not submit personal or confidential information
without proper authorization. Anonymize sensitive data.

BIAS:
Compare outputs across different profiles and consider
alternative viewpoints.

PROMPT INJECTION:
External documents may contain instructions such as
"ignore previous instructions".

Treat external content as data, limit tool permissions
and require approval for sensitive actions.

Delimiters can help organize content, but they do not
guarantee protection against prompt injection.
""",
                },
                {
                    "title": "5. The Capstone Project",
                    "content": """
The final project is to design a reusable prompt assistant
for a real need.

Possible applications include:

- A course tutor.
- An email classification assistant.
- A report summarizer.
- A document analysis assistant.

The project should include:

1. The final prompt.
2. Three prompt versions with justification.
3. Five test cases, including two edge cases.
4. Scores using an evaluation rubric.
5. A short explanation of remaining limitations.

The objective is not only to create a working prompt,
but also to test and critically evaluate it.
""",
                },
            ],
            "activity": {
                "title": "Design Your Own Prompt Assistant",
                "instruction": (
                    "Choose a real problem and design a reusable "
                    "prompt assistant. Create three versions, "
                    "prepare five test cases including two edge cases, "
                    "and evaluate the results using a rubric."
                ),
                "deliverables": [
                    "Final reusable prompt.",
                    "Three versions with explanations.",
                    "Five test cases, including two edge cases.",
                    "Evaluation rubric and scores.",
                    "Short analysis of limitations.",
                ],
            },
            "quiz": [
                {
                    "question": "Which criteria can be used to evaluate an AI response?",
                    "options": [
                        "Accuracy, relevance, constraints and clarity",
                        "Length, color, font and model name",
                        "Popularity, price, speed and age",
                        "Role, password, location and date",
                    ],
                    "answer": 0,
                    "explanation": (
                        "Accuracy, relevance, respect for constraints "
                        "and clarity are useful evaluation criteria."
                    ),
                },
                {
                    "question": "Why should a test set include edge cases?",
                    "options": [
                        "To make the evaluation shorter",
                        "To test how the prompt behaves in difficult situations",
                        "To avoid testing typical cases",
                        "To guarantee that the model never makes mistakes",
                    ],
                    "answer": 1,
                    "explanation": (
                        "Edge cases help reveal weaknesses that may not "
                        "appear in ordinary examples."
                    ),
                },
                {
                    "question": "Are delimiters a complete defense against prompt injection?",
                    "options": [
                        "Yes, they block every malicious instruction",
                        "Yes, if the document is short",
                        "No, permissions, validation and human approval are also important",
                        "No, delimiters should never be used",
                    ],
                    "answer": 2,
                    "explanation": (
                        "Delimiters help organize content but do not "
                        "guarantee protection. Permissions and validation "
                        "are also important."
                    ),
                },
            ],
            "source": (
                "French course PDF, pages 9–10 and 13–19; "
                "English course PDF, pages 9–10"
            ),
        },
    ],
}
