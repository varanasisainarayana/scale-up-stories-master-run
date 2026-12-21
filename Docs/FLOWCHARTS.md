# MasterRun flowcharts

Eight diagrams. They render on GitHub and in any Markdown viewer that supports Mermaid. A page you can open in a browser is in `Docs/flowcharts.html` (needs internet once, to load the diagram library).

Legend: **rounded boxes** are steps Claude does; **diamonds** are decisions; **hexagons** are approval gates where only you decide.

---

## 1. The whole pipeline, start to finish

```mermaid
flowchart TD
    A([You give Claude a video<br/>podcast or case study]) --> B[01 Analyse<br/>transcript, topic, facts, names]
    B --> C[02 Find shorts<br/>start and end on real pauses]
    C --> G1{{"Gate 1: you approve the shorts"}}
    G1 --> D[04 Style<br/>one master style]
    D --> G2{{"Gate 2: you approve the style"}}
    G2 --> E[05 Assets<br/>pictures, logos, cards<br/>only with your permission]
    E --> F[06 Edit<br/>captions, hook, stamps, cut-aways]
    F --> H[07 QA<br/>technical checks + frame-by-frame look]
    H --> G3{{"Gate 3: you approve each video"}}
    G3 --> I[08 Distribution<br/>one short per account<br/>title, caption, hashtags, end card]
    I --> G4{{"Gate 4: you approve every post"}}
    G4 --> J[09 Schedule and publish<br/>YouTube and Instagram APIs]
    J --> G5{{"Gate 5: you approve the schedule<br/>and say go live"}}
    G5 --> K[Posts are live<br/>links saved to Analytics]
    K --> L[10 Analytics<br/>numbers, report, proposals]
    L -. "what to try next" .-> A
```

**Project states** (stored in `Projects/<id>/manifest.json`): Created → Analyzing → Shorts extracted → Awaiting shorts approval → Styling and editing → Awaiting video approval → Ready for distribution → Awaiting publishing approval → Scheduled → Published → Analytics available.

---

## 2. Who does what

```mermaid
flowchart LR
    U([You<br/>prompts and decisions]) <--> CC[Claude Code<br/>reads MASTER_PROMPT and the 10 skills]
    CC --> MR[MasterRun folder<br/>scripts, styles, state, approvals]
    MR --> LOCAL[On your Mac<br/>FFmpeg, Whisper, Remotion]
    CC --> WEB[Claude in Chrome<br/>only if you allow it]
    MR --> YT[YouTube Data API]
    MR --> IG[Instagram Graph API]
    WEB --> PICS[Web pictures<br/>logged with source and licence]
    MR -. "never leaves the Mac" .-> SEC[(.env and credentials)]
```

You never need a terminal. Claude runs the scripts and shows you what happened.

---

## 3. The three layers of permission

```mermaid
flowchart TD
    P1["Layer 1: Claude Code permissions<br/>run commands and edit files in the MasterRun folder<br/>you answer Claude Code's own prompts"]
    P2["Layer 2: MasterRun permission per project<br/>Chrome pictures, Canva AI, stock sites, fonts, apps, connectors<br/>Claude asks, you answer in chat, it is recorded"]
    P3["Layer 3: account permissions<br/>Meta token for Instagram, Google sign-in per YouTube channel<br/>you create them once, Claude never sees a password"]
    P1 --> P2 --> P3
    P3 --> OK([Claude can post on your behalf])
    P2 --> Q{"Used an outside tool<br/>without a recorded yes?"}
    Q -- yes --> X([Script refuses and stops])
    Q -- no --> OK2([Continue])
```

---

## 4. How an approval works

```mermaid
flowchart TD
    S[Claude shows exactly what is being approved] --> Y{You answer}
    Y -- "approve" --> R[Approval recorded with a fingerprint of the item]
    Y -- "change" --> CH[Claude changes only that item]
    Y -- "reject" --> RJ[Item goes back one step, reason saved]
    CH --> S
    RJ --> S
    R --> NEXT([Next stage])
    R -. "item edited later" .-> V[Fingerprint no longer matches<br/>approval is void]
    V --> S
```

An approval belongs to one exact item. Change a short's timing, a style value, a caption or a schedule time, and that item must be approved again. Nothing publishes with a void approval.

---

## 5. Making one short (the editing detail)

```mermaid
flowchart TD
    T[Transcript with timings] --> P[Split the short at real pauses]
    P --> L[Listen again phrase by phrase in Telugu]
    L --> CP[Claude writes Roman-script captions<br/>marks each line high, medium or low confidence]
    CP --> RV{{"You review low-confidence lines<br/>or say render as is"}}
    RV --> BS[Beat sheet: when you see the presenter,<br/>a picture, a stamp, a card]
    BS --> PM{"Outside pictures needed?"}
    PM -- yes --> ASK{{"You allow Chrome for this project<br/>and approve the picture list"}}
    PM -- no --> PL
    ASK --> PL[Write the edit plan<br/>and check it against the style rules]
    PL --> RD[Render 1080 x 1920]
    RD --> QA[QA: size, loudness, black frames, frozen picture]
    QA --> LK[Look at the frames: hook, captions,<br/>pictures match the words, numbers match]
    LK --> OK{All good?}
    OK -- no --> FIX[Fix the plan, render that video again]
    FIX --> RD
    OK -- yes --> G3{{"Gate 3: you approve the video"}}
```

---

## 6. From approved video to live post

```mermaid
flowchart TD
    A[Approved videos] --> B[Assign: each account gets ONE short<br/>spread evenly]
    B --> C[Write title, caption and hashtags per account<br/>different wording each, true to the clip]
    C --> D[Validate: limits, hashtags, duplicates]
    D --> E[Finalize: copy with Follow @handle end card]
    E --> G4{{"Gate 4: approve all posts"}}
    G4 --> F[Propose times]
    F --> G5{{"Gate 5: approve the schedule<br/>and say go live"}}
    G5 --> T[Test first: ONE Instagram and ONE YouTube post]
    T --> TC{Both worked?}
    TC -- no --> DBG[Stop and diagnose, do not retry blindly]
    TC -- yes --> ALL[Publish the rest]
    ALL --> V[Verify each link on the platform]
    V --> REG[Save links to Analytics/Published-Posts]
    ALL --> FAIL{An upload failed?}
    FAIL -- "before the publish step" --> CHK[Check the account for a post]
    CHK -- "no post" --> RETRY[Release the claim, reschedule, try again]
    CHK -- "post exists" --> REC[Record it, never post twice]
    FAIL -- "after upload started<br/>no confirmation" --> NC[needs_check: you look at the account first]
```

---

## 7. The analytics loop

```mermaid
flowchart LR
    L[Links saved in<br/>Analytics/Published-Posts] --> F[Collect numbers from YouTube and Instagram]
    F --> S[(Dated snapshots<br/>Analytics/YouTube and Instagram)]
    S --> R[Report: by short, account, hook, hour<br/>Analytics/Reports]
    R --> C[Claude reads it critically:<br/>sample size, freshness, fairness]
    C --> P[Proposals: hooks, length, times, styles]
    P --> Y{{"You decide what to change"}}
    Y --> N([Next project])
```

Wait about 48 hours before the first useful reading; YouTube watch-time figures lag 2 to 3 days.

---

## 8. Podcast or case study: what changes

```mermaid
flowchart TD
    V([Your video]) --> Q{"One presenter<br/>or two or more speakers?"}
    Q -- "One presenter<br/>case study" --> CS[Master style works as built<br/>presenter beats + real pictures]
    Q -- "Podcast<br/>two or more speakers" --> PC[Claude needs your help:<br/>who speaks when, who is who]
    PC --> ST{"Do you have a podcast style?"}
    ST -- "no (today)" --> W[Use the master style with caveats<br/>or ask Claude to build a podcast style from a reference]
    ST -- yes --> OK2[Use it]
    CS --> SH[Pick shorts that stand alone]
    W --> SH
    OK2 --> SH
```

Today MasterRun has **one** style, measured from presenter case studies. Podcast support is limited and untested: speaker detection is not built.
