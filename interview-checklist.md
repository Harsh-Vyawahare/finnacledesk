# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.FinnacleDesk operates on a modular design principle in which each module plays a specific role. The chat window receives employee messages, the server manages communication between client and server, while handle(message, asker) sends request to the AI agent that uses the tool to get Finance policie information. Such design simplifies maintenance and further upgrading of the software without having to rewrite it all over again. I wouldn’t consider microservices and multiple agents at the moment.

Module 3a - FinnacleDesk employs a modular design pattern wherein the chat window, server, handle(message, asker), and tools perform different tasks. In module 3a, I included the function get_my_expense_claims in finnacle_mcp_server/server.py, which obtains the claims of the employee via the MCP server. Modularity makes the program easy to maintain, and there is no reason for me to employ microservices or multiple agents.

Module 3b- The FinnacleDesk is built on a modular architecture, where the chat page takes care of messaging, the server handles communication, and handle() acts as the manager for the guard, AI agent, and tools. In Module 3b, I introduced the guard and LangGraph agent loop into the architecture. The use of microservices and agents is not needed at this stage.

Module-6: FinnacleDesk is modularly structured. The chat page gets the messages, the server manages the communication, and handle(message, asker) controls the agent, guard, and tool. This allows for an easy to maintain and expand system without resorting to microservices and multiple agents at this juncture.

2.RAG is used to anchor responses to the real Finance handbook and not just the knowledge that Gemini has. In module 2, relevance is done through vector similarity and top-k retrieval techniques, and the found_rule_ids() function uses a Python set to exclude any citations that have not been found during the search. For instance, FIN-099, which is an invalid ID, will not be validated.

Module-6: RAG is used to provide evidence from the real Finance Handbook and not just from the knowledge of Gemini. In module 2, there is vector similarity and top-k retrieval, and found_rule_ids makes use of Python set to filter out fake rule IDs. Module 6 includes evaluations based on replay.

3.The AI model should not make any judgment on who will have their claims accessed. The function get_my_expense_claims does not take any input from the AI model and will get the identity of the authenticated user from _meta.

Module 3b- The agent cannot make use of another employee’s expense claims that are private. Module 3a obtains the identity of the employee by making use of MCP metadata rather than receiving it as an employee ID. Module 3b uses the guard to filter requests containing another employee’s ID before passing them on to the AI model. The agent is allowed four requests only.

Module-5:- The agent itself cannot approve claims independently or gain access to other employees’ personal claims. In module 5, the approval links are secured through HMAC-SHA256 signatures, while the check_token() function ignores the forged or expired links. The record_decision() method uses an SQL UPDATE query with conditionals to update the claim’s status only once per valid click.

Module-4: The agent should not have access to the other employees' confidential claims. In Module 3a, the employee id of the authenticated user is retrieved from the MCP _meta, whereas Module 3b’s guard does not allow any requests which involve an employee other than the one whose claims the agent is checking. The agent has a limit of only four calls to the AI.

4.Retry Strategy was implemented using Tenacity with max_tries set to 3 and exponential backoff. Waiting time is gradually increasing during each attempt (approximately 1 second for first attempt and 2 seconds for next one), which allows Gemini to recover from its state rather than sending the requests right away. If all attempts fail, the application transforms last exception into GeminiAPIError, which is used by the handler to display user-friendly error message.


5.Model takes in the input message from the employee along with the respective system command to provide the output. This assignment makes use of the fabricated data of employees and the Finance department, and the API key of Gemini is stored in the `.env` file instead of hard-coding or including it in the front-end code. Additionally, I ensure that the identity of the one asking is different from the message itself.

Module 3a- The application utilizes the employee’s message and the system’s instructions to provide answers using fake employee and Finance information. The Gemini API key is placed in .env file and not hardcoded. In Module 3a, the claims module receives the employee information independently via _meta and not from an employee ID sent by the chat or the model.


6.In my solution, I have used various types of data structures based on the type of task to be done. For module 2, I have used vector similarity with top-k query to get relevant rules from the handbook, as well as a set for quick identification of the rule ID. For other modules, graphs and decision tables have been used.

Module 3b- Module 2 employs vector similarity and Top-K retrieval to identify the related Finance rules. Python sets validate the existence of citation rule IDs in the retrieved results. Module 3b leverages LangGraph's StateGraph for controlling the model and tool execution process. Employee IDs are identified using regular expression patterns, and four call limits prevent recursion issues.

Module-4: Module 2 utilizes Vector Similarity and Top-k Retrieval. Module 3b utilizes StateGraph from the LangGraph system for tool/model execution control. Module 4 constructs a collection of normalized (vendor, date) pairs for quick duplicate elimination, prioritized according to FIN-008 > FIN-003 > FIN-001.

Module-5: Module 5 implements the state machine mechanism for controlling the transition of a claim from its manager_review state to its approval/rejection state. It also employs the signed token method and conditional SQL UPDATE to make sure that the first valid click alone updates the claim.

7.The model is then provided with the employee's message and the specific system instruction that must be followed to respond. The project involves using fictitious employee and Finance information, while the Gemini API key is stored in the .env file. I also ensure that the user identity is kept separately from the actual message for the purpose of ensuring that the app does not take anything for granted just because it's been written in the chat by an employee.

Module-4: I am monitoring FinnacleDesk through LangSmith. In the last 7 days, my project has logged 102 traces with 32.3K tokens costing a total of $0.01553. Median latency (P50) was 1.32 seconds, while P99 latency was 10.54 seconds with 4% errors.

Module-6: My project has generated 130 traces, used up 58.9K tokens, and has cost $0.03 in the past 7 days. I measure FinnacleDesk performance via LangSmith. The latency for P50 is 1.40 seconds, the P99 latency is 14.51 seconds, and the error rate is 3%.

8.
Module-1 answer:- The modules in FinnacleDesk were done one after another, and not from scratch, but using the given starter project. My role here is to define the requirements, guide Kiro through implementation, check its code output and test the result with the regression test and chat interface. I also keep track of project history through Git commits, module tags and Kiro's notes on the implementation process. I do not see Kiro as just a coding tool; on the contrary, I analyze all its output. For instance, I had doubts about the implementation of the retry timer because the timer restarted at every retry. So I asked it to make a change in the implementation scheme.

Module-2 answer - FinnacleDesk module was developed in stages with the help of starter project that was given. The tool used in developing the module was Kiro, which gave suggestions, but I tested my way out by running regression tests and measuring progress through Git commits, tags and history guide. One suggestion that I did not agree with was the design of retry timer, where the timer started on every retry.

Module 3a - Expense claim tool was developed based on the starter code and help from Kiro. I looked at its implementation, the privacy requirements for it, and validated it with 7 tests in tests/test_module3a.py. The sorting of claims based on 'submitted_on' field was one suggestion that I decided not to follow.

Module 3b- FinnacleDesk was developed module-by-module using the starter code provided for each module. I reviewed Kiro’s plans, facilitated code generation, examined the code and ran tests to check the implementation. Module 3a focused on the expenses claims component. Module 3b focused on the privacy guard and LangGraph agent component. Also handled Git commit and tag management, and documentation. I used Kiro as an intelligent coding assistant and not a blind one. For instance, I didn’t sort by submitted_on since the requirement asked for expense_date.

Module-4: FinnacleDesk was implemented by me module by module using the starting code project given. I have worked on claims tool in Module 3a and privacy guard and LangGraph Agent in Module 3b and I am working on deterministic claim rules in Module 4. I am assisted by Kiro in writing code, check its suggestions, perform testing and maintain version control through Git. Sorting of claims based on submitted_on was not considered due to requirements of expense_date.

Module-5: In module 5, I did some work on secure approval links using HMAC-SHA256 signatures and first click wins approach. I helped Kiro with their understanding of the code for four functions in links.py and tested the behavior using locked tests.

Module-6: The module of FinnacleDesk was built up piece by piece using the starter project that had been supplied along with the help of Kiro for programming. The modules include the expense claims module, privacy guard, LangGraph agent, deterministics claims rules, and secure approval links.