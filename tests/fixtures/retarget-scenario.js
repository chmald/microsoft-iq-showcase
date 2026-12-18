window.IQ_SCENARIO = {
  "meta": {
    "title": "One question, four IQs",
    "subtitle": "How an agent answers a single business question with the four capabilities of Microsoft IQ",
    "company": "Tailspin Health",
    "persona": "People operations lead",
    "microsoftIq": "A unified intelligence layer for enterprise AI—one where every agent and Copilot interaction is grounded in a shared, continuously evolving understanding of the organization.",
    "syntheticNotice": "Synthetic example - not output from any Microsoft product",
    "simulatedNotice": "Simulated: nothing was sent or changed"
  },
  "guard": {
    "domainTerms": [
      "tailspin", "onboarding", "hire", "hires", "badge", "laptop", "laptops",
      "orientation", "cohort", "screening", "background", "equipment", "start"
    ]
  },
  "iqs": [
    {
      "id": "work",
      "name": "Work IQ",
      "color": "#0078D4",
      "icon": "m365-people",
      "asks": "How do people here work?",
      "definition": "Live understanding of how employees work, with context on people, collaboration, and workflows.",
      "provides": ["Mail", "Meetings", "Calendar", "Files", "Chats", "People"],
      "access": ["MCP", "A2A", "REST"],
      "notes": "Delegated user identity: Work IQ sees only what the signed-in user can access.",
      "focusNote": "Delegated user identity: Work IQ sees only what the signed-in user can access."
    },
    {
      "id": "fabric",
      "name": "Fabric IQ",
      "color": "#036C70",
      "icon": "fabric",
      "asks": "What is the live state of the business?",
      "definition": "The live state of the business, so agents understand business entities and their relationships, properties, actions, and rules.",
      "provides": ["OneLake data", "Power BI semantic models", "Ontology (preview)"],
      "access": ["MCP", "Data agents"],
      "notes": "An ontology defines entity types, properties, relationships and rules in business language and binds them to live data. Rules are written in natural language and applied by the agents that use the ontology.",
      "focusNote": "Ontology (preview): entity types, properties, relationships and rules in business language, bound to live data."
    },
    {
      "id": "foundry",
      "name": "Foundry IQ",
      "color": "#5C2D91",
      "icon": "foundry-iq",
      "asks": "What do our policies and documents say?",
      "definition": "Curated institutional knowledge on the context of policies, authoritative documents, and reusable knowledge bases.",
      "provides": ["Knowledge bases", "Knowledge sources", "Agentic retrieval", "Citations"],
      "access": ["REST / SDK", "MCP"],
      "notes": "A knowledge base groups knowledge sources. Agentic retrieval plans sub-queries, runs them in parallel, reranks, and returns grounded results with citations. It is permission-aware: the end-user identity must be passed through.",
      "focusNote": "Permission-aware when set up: ACLs must be configured and the end-user identity passed through, so each user sees only the passages they are allowed to see."
    },
    {
      "id": "web",
      "name": "Web IQ",
      "color": "#A4262C",
      "icon": "web-globe",
      "asks": "What is happening in the world right now?",
      "definition": "Fresh, real-world intelligence from across the web.",
      "provides": ["Titles", "URLs", "Snippets", "Timestamps", "Provenance"],
      "access": ["REST", "MCP", "SDK"],
      "notes": "Web IQ returns ranked, citation-ready context. It does not write the final answer - the agent does.",
      "focusNote": "Web IQ returns ranked, citation-ready context (titles, URLs, snippets, timestamps, provenance). It does not write the final answer - the agent does."
    }
  ],
  "question": "Which new hires are at risk of a late first day, why, and what should we do?",
  "plan": [
    { "iq": "work", "subquestion": "What has the team said about readiness, and what did we already decide?" },
    { "iq": "fabric", "subquestion": "Which start plans are at risk right now, and which items are missing?" },
    { "iq": "foundry", "subquestion": "What do our policies say about changing dates and loaning devices?" },
    { "iq": "web", "subquestion": "Is anything happening outside the company that explains the slip?" }
  ],
  "evidence": {
    "work": [
      {
        "id": "W1", "kind": "mail", "icon": "m365-mail",
        "title": "Badge printing slips two days for the Monday group",
        "snippet": "The badge vendor moved printing to Wednesday. Building access for the Monday group will not be ready on day one.",
        "meta": "Mail - Dana Whitfield, Facilities Lead - Tue 08:40",
        "cite": "[W1]"
      },
      {
        "id": "W2", "kind": "meeting", "icon": "m365-calendar",
        "title": "People sync: hold two first days pending checks",
        "snippet": "Decision recorded: keep two first days on hold until the checks clear. Review again on Thursday.",
        "meta": "Meeting - Mon 15:00",
        "cite": "[W2]"
      },
      {
        "id": "W3", "kind": "file", "icon": "m365-files",
        "title": "Readiness tracker",
        "snippet": "Lists 12 upcoming hires with device, access and training status. Roles with sensitive data are flagged.",
        "meta": "Spreadsheet - updated yesterday",
        "cite": "[W3]"
      },
      {
        "id": "W4", "kind": "people", "icon": "m365-people",
        "title": "People to loop in",
        "snippet": "Dana Whitfield (Facilities Lead) and Ravi Menon (IT Service Desk Lead) handled the last two similar slips.",
        "meta": "People - from recent collaboration",
        "cite": "[W4]"
      }
    ],
    "fabric": {
      "graph": {
        "label": "Ontology (preview)",
        "nodes": [
          { "id": "candidate", "label": "Candidate", "x": 58, "y": 48 },
          { "id": "offer", "label": "Offer", "x": 208, "y": 48, "value": "9 at risk" },
          { "id": "plan", "label": "Start plan", "x": 358, "y": 48 },
          { "id": "device", "label": "Device", "x": 283, "y": 150 },
          { "id": "access", "label": "Access", "x": 433, "y": 150, "value": "+2 days" }
        ],
        "edges": [
          { "from": "candidate", "to": "offer", "label": "accepts" },
          { "from": "offer", "to": "plan", "label": "creates" },
          { "from": "plan", "to": "device", "label": "needs" },
          { "from": "plan", "to": "access", "label": "waits on" }
        ]
      },
      "rule": {
        "id": "R1",
        "title": "Business rule, in natural language",
        "text": "A plan is at risk when a required item is not ready two days before the first day.",
        "meta": "Applied by the agent that uses the ontology",
        "cite": "[R1]"
      },
      "facts": [
        {
          "id": "F1", "kind": "fact", "icon": "fabric-graph",
          "title": "9 plans at risk",
          "snippet": "A required item is not ready two days before the first day for 9 of 12 upcoming plans.",
          "meta": "Ontology: Start plan - live",
          "cite": "[F1]"
        },
        {
          "id": "F2", "kind": "fact", "icon": "fabric-lakehouse",
          "title": "Monday group is +2 days on building access",
          "snippet": "Access readiness moved from Fri 9 to Tue 13. Badge printing is the blocker.",
          "meta": "Ontology: Access - live",
          "cite": "[F2]"
        },
        {
          "id": "F3", "kind": "fact", "icon": "fabric-semantic-model",
          "title": "Engineering exposure",
          "snippet": "6 of the 9 at-risk plans are engineering roles. 4 still wait on devices from one vendor batch.",
          "meta": "Semantic model - refreshed 15 min ago",
          "cite": "[F3]"
        }
      ],
      "action": {
        "id": "A1",
        "label": "Move first day",
        "note": "Governed action - needs approval",
        "gated": true
      }
    },
    "foundry": [
      {
        "id": "K1", "kind": "policy", "icon": "policy",
        "title": "First-day change approval",
        "snippet": "Moving a first day inside five days of the original date needs director sign-off.",
        "meta": "People Policy v4, section 3.1",
        "cite": "[K1]"
      },
      {
        "id": "K2", "kind": "standard", "icon": "file",
        "title": "Loaner device standard",
        "snippet": "A loaner device can be issued for up to ten days while the ordered device is late.",
        "meta": "IT Device Standard, section 6",
        "cite": "[K2]"
      },
      {
        "id": "K3", "kind": "policy", "icon": "policy",
        "title": "Security training requirement",
        "snippet": "Hires in sensitive-data roles must finish security training within 48 hours of their first day.",
        "meta": "Security Policy v2, section 2",
        "cite": "[K3]"
      }
    ],
    "web": [
      {
        "id": "N1", "kind": "news", "icon": "web-globe",
        "title": "Transit strike announced for Tuesday",
        "snippet": "Rail and bus workers plan a 24-hour stoppage, which may disrupt commutes for new employees.",
        "meta": "City Ledger (fictional) - published 3 hours ago",
        "cite": "[N1]"
      },
      {
        "id": "N2", "kind": "news", "icon": "alerts",
        "title": "Check vendors report processing backlog",
        "snippet": "Two large vendors quote 4 to 6 business days instead of the usual 2.",
        "meta": "Workforce Weekly (fictional) - published 1 hour ago",
        "cite": "[N2]"
      }
    ]
  },
  "answer": {
    "summary": "Nine of twelve upcoming plans are at risk of a late first day. The main causes are badge printing and pending checks, and a transit strike adds pressure on Tuesday.",
    "points": [
      {
        "text": "9 of 12 plans have a required item that is not ready two days before the first day. The Monday group is 2 days late on building access.",
        "cites": ["F1", "F2", "R1"]
      },
      {
        "text": "Facilities confirmed the badge slip, and vendors quote longer turnaround times, so the delay is unlikely to clear on its own.",
        "cites": ["W1", "N2"]
      },
      {
        "text": "Two first days are already on hold. Six at-risk plans are engineering roles that may qualify for loaner devices.",
        "cites": ["W2", "F3", "K2"]
      }
    ],
    "actions": [
      {
        "label": "Move the Monday group's first day by two days",
        "gated": true,
        "cites": ["F2", "K1"]
      },
      {
        "label": "Issue loaner devices to the engineering hires",
        "gated": true,
        "cites": ["K2", "W3"]
      },
      {
        "label": "Book security training for the first available slot",
        "gated": true,
        "cites": ["K3", "W3"]
      }
    ],
    "approvalNote": "Every action waits for a human decision."
  },
  "composition": {
    "statusNote": "Status varies by surface - see docs/10-working-together.md. Fabric ontology and the Work IQ and Fabric knowledge sources are preview.",
    "identityNote": "The user's identity should travel with the request. Each IQ trims differently: Work IQ is user-scoped, Fabric data agents run as the requesting user, and Foundry IQ needs configured ACLs plus the user token.",
    "patterns": [
      {
        "id": "A",
        "title": "Pattern A - the agent fans out",
        "summary": "The agent calls each IQ through its own endpoint, then synthesizes one answer.",
        "agentNote": "Synthesizes one cited answer",
        "steps": [
          "The agent receives the question with the user's identity",
          "It calls Work IQ, Fabric IQ, Foundry IQ and Web IQ, each on its own endpoint",
          "It combines the evidence and writes one cited answer"
        ],
        "targets": [
          { "iq": "work", "protocols": ["MCP", "A2A", "REST"] },
          { "iq": "fabric", "protocols": ["MCP", "Data agent"], "preview": true },
          { "iq": "foundry", "protocols": ["REST / SDK", "MCP"] },
          { "iq": "web", "protocols": ["REST", "MCP", "SDK"] }
        ]
      },
      {
        "id": "B",
        "title": "Pattern B - one knowledge base",
        "summary": "The agent calls one Foundry IQ knowledge base. Agentic retrieval queries indexed content and remote sources, and returns cited results.",
        "agentNote": "Writes the answer from cited results",
        "steps": [
          "The agent receives the question with the user's identity",
          "It calls one Foundry IQ knowledge base",
          "Agentic retrieval plans sub-queries, runs them in parallel, reranks, and returns cited results"
        ],
        "hub": {
          "label": "Foundry IQ knowledge base",
          "detail": "Agentic retrieval across its knowledge sources",
          "stages": ["Plan sub-queries", "Run them in parallel", "Rerank", "Return cited results"],
          "iq": "foundry",
          "protocols": ["REST / SDK", "MCP"]
        },
        "sourcesLabel": "Indexed content plus remote knowledge sources",
        "sources": [
          { "iq": "foundry", "label": "Indexed content" },
          { "iq": "fabric", "label": "Fabric ontology / data agent", "preview": true },
          { "iq": "work", "label": "Work IQ", "preview": true },
          { "iq": "web", "label": "Web" }
        ]
      }
    ]
  },
  "takeaways": [
    { "iq": "work", "text": "Work IQ brings how people work: the thread, the decision and the people to loop in - only what the signed-in user can see." },
    { "iq": "fabric", "text": "Fabric IQ brings the live state of the business: entities, relationships and rules the agent can apply to current data." },
    { "iq": "foundry", "text": "Foundry IQ brings policies and standards as grounded passages with citations, trimmed to the user's permissions when ACLs and the user token are in place." },
    { "iq": "web", "text": "Web IQ brings fresh external context as ranked, citation-ready results. The agent still writes the answer." }
  ],
  "links": [
    { "label": "Microsoft IQ overview", "href": "https://learn.microsoft.com/en-us/microsoft-iq/", "note": "The unified intelligence layer for enterprise AI" },
    { "label": "Fabric IQ overview", "href": "https://learn.microsoft.com/en-us/fabric/iq/overview", "note": "Entities, relationships, properties and rules" },
    { "label": "What is Foundry IQ", "href": "https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq", "note": "Knowledge bases and agentic retrieval" },
    { "label": "Work IQ", "href": "https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/work-iq", "note": "People, collaboration and workflows" },
    { "label": "Web IQ", "href": "https://learn.microsoft.com/en-us/web-iq/", "note": "Fresh, citation-ready web context" }
  ],
  "steps": [
    {
      "id": "intro", "title": "Meet the four IQs", "view": "intro",
      "caption": "Microsoft IQ is one intelligence layer with four complementary capabilities.",
      "notes": "Set the frame: one business question, four kinds of context. Everything shown is synthetic."
    },
    {
      "id": "ask", "title": "A business question arrives", "view": "ask",
      "caption": "The user asks in plain language. Their identity travels with the request.",
      "notes": "Read the question aloud. The four lanes are idle: nothing has been fetched yet."
    },
    {
      "id": "plan", "title": "The agent plans", "view": "plan",
      "caption": "The agent splits the question into one sub-question per IQ.",
      "notes": "Each sub-question matches what that IQ is good at."
    },
    {
      "id": "work", "title": "Work IQ: how people work", "view": "lane", "iq": "work",
      "caption": "Mail, meetings, files and people - limited to what the signed-in user can access.",
      "notes": "Highlight the delegated identity."
    },
    {
      "id": "fabric", "title": "Fabric IQ: the live state of the business", "view": "lane", "iq": "fabric",
      "caption": "An ontology links entities to live data. The rule is plain language; the agent applies it.",
      "notes": "Walk the graph left to right. The governed action needs approval. Ontology is in preview."
    },
    {
      "id": "foundry", "title": "Foundry IQ: policies with citations", "view": "lane", "iq": "foundry",
      "caption": "Agentic retrieval returns grounded passages with citations, trimmed to the user's permissions when ACLs and the user token are in place.",
      "notes": "Each passage carries a citation chip."
    },
    {
      "id": "web", "title": "Web IQ: fresh outside context", "view": "lane", "iq": "web",
      "caption": "Ranked, citation-ready results with timestamps and provenance. Web IQ does not write the answer.",
      "notes": "The publishers here are fictional."
    },
    {
      "id": "answer", "title": "One grounded answer", "view": "answer",
      "caption": "Every point cites its evidence. Every action waits for a human decision.",
      "notes": "Click Approve, Edit or Decline to show the simulation."
    },
    {
      "id": "under-the-hood", "title": "Under the hood: two composition patterns", "view": "composition",
      "caption": "Fan out to each IQ, or ask one Foundry IQ knowledge base that reaches the others.",
      "notes": "Both patterns are documented. Status varies by surface."
    },
    {
      "id": "takeaways", "title": "Takeaways", "view": "takeaways",
      "caption": "One question, four kinds of context, one answer a human can approve.",
      "notes": "Close with one takeaway per IQ."
    }
  ]
};
