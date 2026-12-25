Title: Thread by @bcherny on Thread Reader App

URL Source: https://threadreaderapp.com/thread/2135821781680509089.html

Markdown Content:
559 views

[![Image 1: Boris Cherny Profile picture](https://pbs.twimg.com/profile_images/1902044548936953856/J2jeik0t_bigger.jpg)](https://threadreaderapp.com/user/bcherny)

I created Claude Code in 2024. Since then, the team has shipped so many new features, and the model has become way more capable.

A lot has changed since the last time I shared how I use Claude Code. The way I use it now is different than how I used it a year ago.

So here goes. This is how I use Claude Code today.

1/  I do 95% of my work in Projects, and 5% in Tag

In the past, I used a bunch of terminal tabs with many checkouts of the same repo, cycling between them to keep my Claudes unblocked. But those of us used to working like that know it can become tedious: it fragments your attention, and you spend all your time switching between tabs rather than doing the work.

Projects help with this, and are my favorite way to write code these days. I work on a few Projects at a time, and I give them big tasks (like "build a local egress proxy" in the screenshot). Claude then orchestrates subagents to do the work, and bubbles up to me when it needs help. It does more work at a time than a single session would have, so I don't need to constantly unblock it.

When I'm not using Projects, I use Tag in Slack. I don't use CLI much anymore, though many colleagues still prefer it. There's no one size fits all approach -- everyone is different.

To try it, create a project from the Code tab in the Claude desktop app.[![Image 2: Image](https://pbs.twimg.com/media/HaPi8oYasAA4hy7.jpg)](https://pbs.twimg.com/media/HaPi8oYasAA4hy7.jpg)

2/  I run everything in the cloud

Two years ago, the magic of Claude Code was that it ran locally. But over time, I hit a bunch of pain points: I had to keep my laptop open, I had to maintain multiple local checkouts and remember to clean up old git worktrees, I had to deal with my laptop crashing from too many parallel tsc's.

About six months ago I switched all my work to running in the cloud and haven't looked back. After a bit of setup, the pain was gone, and Claude could run for hours, days, and weeks unattended without me having to babysit it.

I still use local sessions for local-only tasks (eg. debugging slow wifi, cleaning up my hard drive), but everything else happens in the cloud.[![Image 3: Image](https://threadreaderapp.com/images/1px.png)](https://pbs.twimg.com/media/HaPlsVNaYAAjzn8.png)

3/  I use auto mode for everything

If you get tired of clicking yes, yes, yes when Claude asks you whether it can run a command, auto mode is the answer. It uses a second Claude to decide whether or not a tool call should be allowed. It lets Claude run for much longer without needing you to babysit it.

Auto mode is free, and included by default with all plans. These days, it is quite good at allowing the commands you would have allowed without rejecting commands unnecessarily.

It also gets smarter the more you use it. When auto mode does block something it shouldn't have, run /permissions to tell auto mode to allow it this time, or every time going forward.

[claude.com/resources/arti…](https://claude.com/resources/articles/auto-mode-default-in-claude-code)

4/  I give Claude a way to check its work

This might be the one tip that is still as relevant today as it was a year ago.

It's super important that Claude has a way to test its work end-to-end, whether that's the iOS simulator built into the Claude Desktop app, or the Claude Chrome extension so it can click around your website, or a way to start a Docker container with your service running.

Your results will be way better if Claude can verify its work. That way it can spot bugs, test edge cases, and fix visual inconsistencies.

The best way to do this is to create a skill called "verify" with instructions. Put the skill in the relevant .claude/skills/ folder. You can have as many of these as you want in your codebase, and they can even nest. Claude will know to reach for the right one.[![Image 4: Image](https://threadreaderapp.com/images/1px.png)](https://pbs.twimg.com/media/HaPovSVawAA5PHR.jpg)

5/  I use routines a ton

Routines are a way for Claude to do work on a schedule, without you having to check in. I use routines for a whole bunch of maintenance-style tasks every week:

- Deleting dead code  
 - Fuzzing the app to find crashes  
 - Inlining shipped experiments  
 - Fixing flaky tests  
 - Optimizing CI speed  
 - Reducing bundle size  
 - Keeping docs up to date  
 - etc.

To start a routine, just ask Claude or Tag. You don't have to spend a long time crafting the perfect prompt -- Claude will get what you mean.

6/  I tell Claude what I want, but am not too prescriptive

With older models you had to tell Claude exactly what you want, step by step, and to monitor progress carefully. If you didn't, it would not do what you want it to.

Nowadays, just give Claude a high level prompt the way you would a coworker. For example, say you want Claude to fix your flaky tests.

Bad prompt: "audit every unit test in tests/unit/ and run them 5 times to find flaky tests. record results in results.txt. then start a new agent to check each result. then give me the list so I can confirm and tell you which tests to fix."

Good prompt: "fix the root causes for all our flakies. use the data from ci to find flakes. be exhaustive. do it weekly."

7/  I give Claude my tools and MCPs

Often when Claude makes the wrong call or isn't looking at the big picture, it's because it doesn't have enough context. In each case, I ask: what is the context Claude would have needed to do this better?

Over time, I've ended up with a few MCPs that Claude Code has access to in every session: Github, Datadog, Slack, BigQuery, Google Docs, and a few others. These are the tools we use at work, and by giving them to Claude, it sees the same context I do.

Configure your MCPs here: [claude.ai/code#settings/…](https://claude.ai/code#settings/plugins/yours)

8/  I document product principles, design principles, and threat models in the code

Another piece of context that I have been finding increasingly important are the set of principles we use to build each product. I have started experimenting with putting these in my repos:

- docs/PRODUCT.md  
 - docs/DESIGN.md  
 - docs/SECURITY.md

These are a useful way to share principles between team members and Claude, so that the model does things our way rather than the way it assumes a product should work.

Threat models are especially useful, since without them, Claude can assume the worst and be overly conservative. By clearly documenting what you care about from a security point of view, Claude tends to make much better decisions.

9/  I automate my code review, stewarding, and approvals

At Anthropic, most of our code reviews, stewarding (fixing tests and builds and resolving review comments so that a PR can land), and PR approvals are done by Claude. This not only reduces the review burden for people, but somewhat surprisingly, it also improves reliability and quality, since Claude's reviews are more thorough than a person's would have been.

You can decide what effort level to use, or run review in your session with "/code-review medium" (or whatever effort). For a cheap and fast review use low effort. Personally I run all my reviews in CI, but some people prefer doing it as part of their Code session.

More about how we do it here: [claude.dev/blog/solving-c…](https://claude.dev/blog/solving-code-review-at-anthropic/)

More about Code Review: [claude.com/product/code-r…](https://claude.com/product/code-review)

10/  I use Claude to optimize all the things

Since Opus 4.8, I've found Claude to be excellent at optimization. I use this all over the place, from speeding up CI time, to reducing bundle sizes, to improving product performance. It's especially important to combine this with #4, so Claude can profile and test its work end to end.

Examples:

- "optimize 90th percentile ci time to be <5 mins, and keep tuning it weekly"  
 - "make it so when I click the blue button the page loads in <500ms. keep iterating and testing till you hit that"

11/  I love asking Claude for explanatory videos and artifacts

When I work in new codebases or have Claude build complex systems, I like using interactive artifacts and videos to get a high level understanding of the code. Claude is really good at generating these! It feels like pairing with someone on a whiteboard. I can ask follow-up questions so Claude can explain tradeoffs, key decisions, core systems, etc.

I often include these artifacts in code reviews and share them with coworkers to discuss technical designs, too.

Here's an example from one of my open source repos: [claude.ai/code/cshk_01VZ…](https://claude.ai/code/cshk_01VZTty5FLrbx8apND1fHQ1ZV71VoPrsZAZu2qhLPSMsGz)[Video 4](https://video.twimg.com/amplify_video/2135817256907292672/vid/avc1/480x270/xN2dkFA5zYWUNvgQ.mp4)

12/  I ask Claude for things that I think are too hard

Ok, final tip, and this is one I think people get wrong the most. Many of us use LLMs the same way we did when we started. But the thing is, Claude is getting smarter every couple of months, each time a new model comes out! The kind of work you can ask Opus 5.6 for looks nothing like the small tasks that Opus 4 could do.

The next time you prompt Claude, try to ask it for an even bigger version of what you want it to do. Instead of fixing a test, have it fix all the tests and keep them fixed. Instead of fixing a bug, have it monitor your feedback queue and fix and verify each bug. Instead of building a small part of a system, have it design and build the whole thing, keeping you in the loop on key architectural decisions so you can guide it.

And if Claude can't do it yet, just try again in a month or two. You might be pleasantly surprised.

Hope this was helpful! What are your tips for using Claude Code?

• • •

Missing some Tweet in this thread? You can try to [force a refresh](https://threadreaderapp.com/thread/2135821781680509089.html#)
