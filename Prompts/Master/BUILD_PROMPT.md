# Master Prompt: Build a Reusable AI-Powered Video Editing, Styling, Publishing & Analytics Workflow

## 1. Objective

Build a complete, reusable, AI-powered content production and distribution workflow from scratch using **Master Prompts, Master Skills, Style Definitions, and structured folders**.

Ignore the previously developed application and its implementation. This is an entirely independent workflow that should operate through an AI agent such as Claude, with access to the local Mac environment, desktop applications, Chrome, MCP integrations, and other required tools.

Allow any user to provide a master video, script, reference videos, styling instructions, and social media account configurations, and have the AI agent manage the entire content production lifecycle—from extracting short videos to editing, styling, approval, scheduling, publishing, and performance analysis.

The complete setup should be portable and reusable across different Mac systems and team members.

## 2. Core Workflow

1. Master video, script and case study
2. Video analysis and content understanding
3. Short video extraction
4. Reference video and style analysis
5. B-roll and asset collection
6. Video editing and style generation
7. Quality validation and user approval
8. Social media account mapping
9. Scheduling and publishing approval
10. Publishing to Instagram and YouTube
11. Performance tracking and insights

The entire workflow must be driven by reusable skills and prompts rather than a dedicated web application.

## 3. Master Run Folder Structure

Create a root folder named `MasterRun` that contains everything required to execute this workflow independently. Use the following proposed structure as a starting point. Improve it if necessary while maintaining simplicity, portability, and separation of responsibilities.

```text
MasterRun/
├── README.md
├── CLAUDE.md
├── MASTER_PROMPT.md
├── SETUP_GUIDE.md
├── Skills/
│   ├── 01-Content-Analysis/
│   ├── 02-Shorts-Extraction/
│   ├── 03-Reference-Analysis/
│   ├── 04-Style-Management/
│   ├── 05-Asset-Generation/
│   ├── 06-Video-Editing/
│   ├── 07-Quality-Assurance/
│   ├── 08-Content-Distribution/
│   ├── 09-Scheduling-Publishing/
│   └── 10-Analytics-Insights/
├── Prompts/
│   ├── Master/
│   ├── Editing/
│   ├── Styling/
│   ├── Publishing/
│   └── Analytics/
├── Inputs/
│   ├── Master-Videos/
│   ├── Scripts/
│   ├── Case-Studies/
│   └── User-Instructions/
├── References/
│   ├── Reference-Videos/
│   ├── Reference-Images/
│   ├── Audio/
│   └── Design-References/
├── Styles/
│   ├── Style-01/
│   ├── Style-02/
│   └── Style-03/
├── Assets/
│   ├── Stock-Footage/
│   ├── B-Rolls/
│   ├── Images/
│   ├── Audio/
│   ├── Fonts/
│   └── Generated-Assets/
├── Publishing/
│   ├── Accounts/
│   ├── Credentials/
│   ├── Account-Style-Mapping/
│   ├── Schedules/
│   └── Publishing-History/
├── Projects/
│   └── Project-ID/
│       ├── Analysis/
│       ├── Extracted-Shorts/
│       ├── Styled-Videos/
│       ├── Approvals/
│       └── Final-Exports/
├── Integrations/
│   ├── MCP/
│   ├── Browser/
│   ├── Desktop/
│   └── Tools/
├── Analytics/
│   ├── Instagram/
│   ├── YouTube/
│   └── Reports/
├── Config/
├── Logs/
└── Templates/
```

Every folder must have a clearly defined purpose, and the agent should automatically understand where to read inputs and save outputs.

## 4. Create 10 Master Skills

Create exactly **10 comprehensive master skills**, independently executable and capable of working together.

| No. | Master Skill | Responsibility |
|---|---|---|
| 01 | Content Analysis | Analyze master videos, scripts, transcripts and case studies |
| 02 | Shorts Extraction | Identify and extract engaging short videos |
| 03 | Reference Analysis | Understand reference videos and editing techniques |
| 04 | Style Management | Define, interpret and apply reusable video styles |
| 05 | Asset Generation | Collect or generate stock footage, B-rolls and creative assets |
| 06 | Video Editing | Edit, enhance, style and render videos |
| 07 | Quality Assurance | Validate video quality and manage user approvals |
| 08 | Content Distribution | Map video styles to social media accounts and prepare metadata |
| 09 | Scheduling & Publishing | Schedule, publish and track content delivery |
| 10 | Analytics & Insights | Collect performance metrics and generate recommendations |

### Skill Structure

```text
Skill-Name/
├── SKILL.md
├── MASTER_PROMPT.md
├── INSTRUCTIONS.md
├── WORKFLOW.md
├── RULES.md
├── INPUT_SCHEMA.md
├── OUTPUT_SCHEMA.md
├── TOOLS.md
├── VALIDATION.md
├── EXAMPLES.md
└── Scripts/
```

Each skill must clearly define its purpose, required inputs, expected outputs, execution steps, supported tools, validation rules, error handling, dependencies, and user approval requirements. Use the actual skill format supported by the target AI agent. Avoid unnecessary duplicate instructions.

## 5. Master Prompt and Workflow Orchestration

Create a central `MASTER_PROMPT.md` that acts as the primary orchestrator. When a user opens the `MasterRun` folder in Claude or another compatible AI agent, the agent should automatically understand:

- The purpose of the system, available skills and their responsibilities.
- The folder structure and configuration files.
- How to identify user requirements and select skills in the correct order.
- When to request additional information, permissions and mandatory approvals.
- How to save progress and resume interrupted workflows.
- How to manage multiple projects independently and prevent duplicate processing and publishing.

Support natural-language instructions, for example:

> Analyze this master video and script, extract two engaging shorts, convert both into four different styles, and prepare them for publishing based on my configured social media accounts.

Identify the necessary skills, execute the workflow, and request approval at the appropriate stages.

## 6. Master Video Analysis and Shorts Extraction

Accept a master video, script, transcript, case study, content brief, reference videos, or specific timestamp instructions. Analyze the context, subject, target audience, and key messages.

Identify strong opening hooks, interesting statements, educational moments, storytelling segments, emotional or engaging moments, important facts and insights, standalone short-form segments, and potentially high-retention moments.

Allow the user to specify the number of shorts, preferred duration, target audience, and selection criteria. For every proposed short, provide start and end timestamps, duration, transcript, context, suggested hook, and reason for selection.

Do not remove important context or create misleading clips by combining unrelated statements. Allow the user to review, modify, and approve extracted shorts before styling.

## 7. Reference Video Analysis

Analyze videos provided in `References/Reference-Videos` to understand:

- Composition, framing, editing pace and cut frequency.
- Caption styles, typography, color grading, transitions and motion graphics.
- B-roll placement, background music and sound effects.
- Zoom and camera movement effects, visual storytelling and hook presentation.
- Aspect ratio, resolution, overall presentation and audience engagement techniques.

Save extracted styling information in structured, reusable style definitions. Do not blindly copy reference videos; understand their design principles and apply them appropriately to original content.

## 8. Reusable Video Styling System

Create a flexible styling system inside `Styles`. Support multiple independent styles, each containing its own rules, references, assets and editing instructions.

```text
Styles/
└── Style-01/
    ├── STYLE.md
    ├── RULES.md
    ├── EDITING_PROMPT.md
    ├── style-config.json
    ├── References/
    ├── Fonts/
    ├── Music/
    ├── Effects/
    └── Templates/
```

| Category | Configuration |
|---|---|
| Video format | Aspect ratio, resolution, frame rate |
| Typography | Fonts, sizes, weights and text placement |
| Captions | Animation, highlighting, colors and positioning |
| Editing | Cut frequency, pacing and transitions |
| B-roll | Placement, frequency and selection rules |
| Audio | Background music, sound effects and volume |
| Visuals | Color grading, overlays and motion graphics |
| Branding | Logos, watermarks and brand colors |
| Intro & Outro | Hooks, CTAs and ending sequences |
| Restrictions | Elements and editing techniques to avoid |

Follow each style's rules and allow new styles without modifying the core workflow.

Example: two extracted shorts, each edited in four styles (minimal, cinematic, educational, fast-paced), produce eight unique edited videos. The number of shorts and styles must remain dynamic and configurable.

## 9. Stock Footage, B-Roll and Asset Generation

Use available browser access, desktop applications, MCP integrations, and connected tools to collect or generate stock footage, B-roll, images, motion graphics, background music, sound effects, animations, and other creative assets.

Supported tools may include Chrome for stock footage research, FFmpeg for processing and rendering, Blender for animation and advanced visuals, Edits or other supported editing applications, connected image/video generation tools, MCP servers, and desktop automation tools.

If a required application or integration is unavailable, inform the user and provide instructions for connecting, installing, or opening it. Do not assume unconfigured access. Only use assets with appropriate usage and commercial publishing rights; maintain source and licensing information.

## 10. Desktop, Browser and MCP Integration

Operate on a Mac with authorized desktop and browser access. Create integration configurations for available desktop applications, browser access, MCP servers, command-line tools, editing software, file system permissions, media processing capabilities, and social media APIs.

Perform a capability check before execution. Explain missing tools, why they are required, how to configure them, and available alternatives. Do not make the entire workflow dependent on a single editing application.

## 11. Video Editing and Rendering

Combine extracted shorts, style definitions, reference analysis, and generated assets into complete edited videos. Support trimming, cropping, reframing, captions, B-roll, audio enhancement, noise reduction, transitions, motion graphics, branding, and final rendering.

Every rendered video must have a unique identifier and metadata: source master video, short identifier, applied style, duration, export format and resolution, rendering status, approval status, and assigned publishing accounts.

Maintain intermediate project files so a specific style or video can be modified without repeating the entire workflow.

## 12. User Review and Approval System

User approval is mandatory. Never independently publish content without explicit user approval.

| Approval stage | User reviews |
|---|---|
| Shorts approval | Selected clips and timestamps |
| Style approval | Applied editing styles and visual direction |
| Final video approval | Rendered videos and content quality |
| Distribution approval | Account assignments and publishing metadata |
| Publishing approval | Final publishing schedule |

Allow bulk or individual approvals, rejection, change requests, regeneration of specific styles, and modification of publishing assignments. Save approval records in the project folder. If a video or schedule changes after approval, request approval again for the affected item.

## 13. Publishing Account Management

Create a dedicated `Publishing` folder for Instagram and YouTube accounts. Support multiple accounts and user-provided account information, API credentials, identifiers, and authorization details.

Maintain account identifier, name, platform, category or niche, target audience, preferred styles, publishing preferences, time zone, authentication status, restrictions, and account-specific caption and hashtag rules.

### Credential Security

Never store actual API keys, passwords, access tokens, or refresh tokens in plain-text prompts or shared configuration files. Use macOS Keychain, environment variables, or an appropriate secrets manager. The `Credentials` folder should contain only configuration templates, credential references, and setup instructions. Do not include credentials when sharing `MasterRun`; each user must configure their own authorized accounts.

## 14. Style-to-Account Mapping

Support dynamic many-to-many mapping between styles and social media accounts. One style can map to multiple accounts, and an account can support multiple styles.

| Style | Example assigned accounts |
|---|---|
| Style 01 — Minimal professional | Instagram 01, 02, 03; YouTube 01 |
| Style 02 — Cinematic storytelling | Instagram 04, 05; YouTube 02, 03 |
| Style 03 — Educational content | Instagram 06, 07, 08; YouTube 04, 05 |

After video approval, automatically prepare assignments using configured mappings. Present the complete distribution plan before scheduling or publishing.

### Dynamic Content Distribution Example

- Extracted shorts: 2
- Styles: 4
- Accounts assigned per style: 5
- Unique edited videos: 2 × 4 = 8
- Potential publishing tasks: 2 × 4 × 5 = 40

This assumes every short uses every selected style and is published to every account assigned to that style. Distinguish unique renders from individual publishing tasks to avoid duplicate rendering.

## 15. Content Metadata Generation

Prepare platform-specific metadata before publishing. For Instagram, generate captions, hashtags, cover images, mentions, and calls to action. For YouTube Shorts, generate titles, descriptions, hashtags, visibility settings, and other supported metadata.

Consider video topic, account niche, target audience, style, platform requirements, and user-defined publishing rules. Allow review and modification before final approval.

## 16. Scheduling and Automated Publishing

After the user approves final videos, account assignments, metadata, and schedule, automatically publish at the approved date and time.

Support immediate and scheduled publishing, multiple accounts, account-specific schedules, time zones, daily limits, bulk scheduling, rescheduling, cancellation, failed publishing retries, duplicate prevention, and status tracking.

Use official platform APIs wherever supported and comply with Instagram and YouTube policies. Implement a persistent scheduling mechanism that works independently of an active AI conversation. Document what happens when the Mac is sleeping, offline, or powered off. If reliable unattended publishing requires an external scheduler or hosted service, explain the requirement and obtain approval before configuring it.

Maintain publishing history: video identifier, account, platform, scheduled time, actual publishing time, status, published post URL, and failure details.

## 17. Analytics and Performance Insights

Collect available Instagram and YouTube performance metrics using authorized integrations: views, reach, impressions, likes, comments, shares, saves, watch time, average view duration, audience retention, and subscriber or follower growth where available.

Provide insights on best-performing styles, shorts and accounts; effective hooks; optimal duration and publishing times; audience engagement patterns; underperforming content; and recommendations for future videos.

Generate daily, weekly, monthly, account-specific and style-specific reports as requested. Use insights to recommend improvements, but never automatically modify approved styles or publishing strategies without authorization.

## 18. Project State and Workflow Recovery

Maintain independent execution state for every project:

```text
Created
→ Analyzing
→ Shorts extracted
→ Awaiting shorts approval
→ Styling and editing
→ Awaiting video approval
→ Ready for distribution
→ Awaiting publishing approval
→ Scheduled
→ Published
→ Analytics available
```

Resume interrupted workflows, recover from failures, and continue from the last successfully completed stage. Do not regenerate approved videos or repeat completed publishing tasks unnecessarily. Maintain structured logs, project manifests, processing history, and approval records.

## 19. Portability and Team Member Onboarding

A new user should be able to:

1. Copy `MasterRun` to their Mac.
2. Open the folder in Claude or another supported AI agent.
3. Follow initial setup instructions.
4. Configure tools and MCP integrations.
5. Securely connect Instagram and YouTube accounts.
6. Add reference videos and style definitions.
7. Provide a master video and script.
8. Execute the complete workflow using natural-language instructions.

Avoid hardcoded paths, personal account identifiers, machine-specific configurations, and unnecessary dependencies. Create setup validation to verify environment readiness.

## 20. Mandatory Implementation Rules

- Do not build or depend on the previously developed application.
- Build an independent, folder-based AI workflow.
- Create exactly 10 comprehensive master skills and reusable master prompts.
- Support multiple projects, styles, videos, and publishing accounts without hardcoded counts.
- Do not expose sensitive credentials or publish without explicit approval.
- Do not claim successful editing, rendering, or publishing unless verified.
- Do not assume unavailable desktop, browser, or MCP capabilities.
- Preserve original master videos and source assets.
- Maintain execution logs and project state.
- Follow platform policies and content licensing requirements.
- Make the system modular, scalable, maintainable, and portable.

## 21. Expected Deliverables

Create actual folders, files, skills, prompts, configurations, templates, and supporting scripts.

| Deliverable | Expected output |
|---|---|
| Master Run | Complete root folder structure |
| Master Prompt | Central workflow orchestration prompt |
| Master Skills | 10 independently executable skills |
| Style System | Reusable style definitions and templates |
| Reference System | Reference video analysis instructions |
| Editing System | Extraction, editing and rendering workflows |
| Integrations | Desktop, browser and MCP configurations |
| Account Management | Secure social media account configuration |
| Distribution System | Style-to-account mapping |
| Approval System | Structured user approval mechanism |
| Publishing System | Scheduling and publishing workflows |
| Analytics System | Performance tracking and reporting |
| Documentation | Setup, execution and troubleshooting guides |
| Testing | Sample workflow and end-to-end validation |

Do not provide only a theoretical implementation plan. Create actual reusable files and supporting implementation wherever required tools and permissions are available.

## 22. Clarification Before Implementation

Before starting, analyze the complete requirements and identify missing information, technical dependencies, architectural decisions, and limitations.

Ask me directly if you have questions about target AI agent and skill compatibility, preferred video editing software, desktop/browser access, MCP integrations, style definitions, social media account types and authentication, publishing and scheduling infrastructure, approval stages, or analytics and reporting expectations.

Group related questions and avoid critical assumptions. I will provide necessary clarifications before implementation begins. Once requirements are confirmed, create an implementation plan and proceed with building the complete system from scratch.

## Final Objective

Build a complete **AI-powered content production and distribution system** where the end user only needs to provide the master video, script, references, styling instructions, social media account configurations, and publishing preferences.

**Master Video → Shorts Extraction → Styling → Asset Generation → Video Editing → User Approval → Account Mapping → Scheduling → Publishing → Analytics → Performance Insights.**

The final system should function as a reusable, portable, and extensible content automation workspace that any authorized team member can configure and operate on their Mac using natural-language instructions.
