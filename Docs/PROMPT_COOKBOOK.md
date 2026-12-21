# Prompt cookbook

Paste these into Claude with the MasterRun folder open. Change the words in [brackets]. Claude replies with what it did, what it verified, and what it needs from you.

## Check before you start
- **Is this computer ready?** "Run the MasterRun setup check and tell me in plain words what is missing and how to fix it."
- **Are my accounts connected?** "Which Instagram and YouTube credentials are found? Do not show any values."
- **What is in progress?** "Show me the state of all MasterRun projects."

## First run on a new video (no publishing)
> "Run a first MasterRun on [path]. It is a [case study with one presenter / podcast with names]. Spoken language: [Telugu-English]. Use the master style and keep overlays minimal. Do: analysis, shorts, styling and editing, captions, QA. Do not publish, schedule or touch any account. Stop for my approval at each gate. Ask my permission before using any outside tool. If anything is missing, stop and tell me."

## Stage by stage
| Stage | Prompt |
|---|---|
| Analysis only | "Create a project for [path] and analyse it. Tell me the topic, key facts, names whose spelling you are unsure of, and what you could not hear clearly." |
| Shorts | "Propose [3] shorts of [30 to 45] seconds that make sense on their own. For each: timings, one-line reason, who speaks, what must be fact-checked." |
| Approve shorts | "Approve S1 to S3." / "Change S2 to start at [38.0]." / "Reject S3: [reason]." |
| Style | "Use the master style. Show me what it will look like before I approve." |
| Pictures | "Plan the pictures, logos and cards for each approved short. Show me the list with sources. Do not collect anything yet." |
| Allow Chrome | "Allow Chrome for pictures on this project. Use Wikimedia Commons and official sites first." |
| Approve pictures | "Approve the picture list." / "Swap the [Musk] picture for [another]." |
| Captions | "Write the Roman-script captions and show me every line you are not sure of." |
| Render | "Render, run QA, look at the frames yourself, fix what you find, and send me the files." |
| Approve videos | "Approve S1 to S3." |

## Publishing
| Goal | Prompt |
|---|---|
| Assign shorts | "Assign the approved shorts to my accounts, spread evenly. Show me the table." |
| Hashtags | "Put [#satishdecodes and #scaleupstories] on every account's posts." |
| Write the copy | "Write a title, caption and hashtags for every account. Different wording on each. Only claims the clip makes. Credit any pictures that need it. Show me all of it." |
| Approve copy | "Approve all." |
| End cards | "Make each account's copy with its Follow @handle end card." |
| Propose a schedule | "Propose a schedule starting [tomorrow 9 am], at most [2] posts a day per account, same short 24 hours apart across accounts. Show it before scheduling anything." |
| Publish now | "Publish all now. Test one Instagram and one YouTube post first. If either fails, stop and ask me. My Mac stays on." |
| Check a failed post | "Check whether [account] actually has the post before you retry." |
| Leave one out | "Leave [account] out of this run." |

## Analytics
| Goal | Prompt |
|---|---|
| Save the links | "Save the published links for [project] into the Analytics folder." |
| First numbers | "Take a baseline snapshot of every published post for [project]." |
| Report | "Build the analytics report for [project]. Check sample sizes and how fresh the data is. Tell me what the data shows, what it does not show, and what to test next." |
| Deep numbers (after 2 to 3 days) | "Collect the deep YouTube analytics for [project] and update the report." |
| One account | "How did [account] do compared with the others on the same short?" |
| Next video | "Use what we learned: which hooks and lengths held attention? Propose, do not change anything." |

## Changing and resuming
- "Continue project [id] from where it stopped."
- "Change the caption on S2 line 5 to [text] and re-render only S2."
- "Cancel the scheduled post for [account]."
- "Which of my approvals are out of date?"

## Podcasts
> "This is a podcast with [host] and [guest]. Do not start editing. First tell me what you can do with it today, what you cannot, and what you need from me (who speaks when, a style for two speakers)."

## Ask Claude to explain
- "Explain in plain words what each gate approves."
- "What did you just do, what did you verify, what is still not done?"
- "Why did that check fail, and what will you change?"
