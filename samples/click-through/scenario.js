window.IQ_SCENARIO = {
  "meta": {
    "title": "One question, four IQs",
    "subtitle": "How an agent answers a single business question with the four capabilities of Microsoft IQ",
    "company": "Contoso Outdoors",
    "persona": "Regional operations manager",
    "microsoftIq": "A unified intelligence layer for enterprise AI—one where every agent and Copilot interaction is grounded in a shared, continuously evolving understanding of the organization.",
    "syntheticNotice": "Synthetic example - not output from any Microsoft product",
    "simulatedNotice": "Simulated: nothing was sent or changed"
  },
  "guard": {
    "domainTerms": [
      "contoso", "outdoors", "shipment", "shipments", "carrier", "carriers", "logistics",
      "freight", "congestion", "reroute", "expedite", "storm", "port", "ports",
      "delivery", "warehouse", "tariff"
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
  "question": "Which priority orders are at risk of missing their delivery date this week, why, and what should we do?",
  "plan": [
    { "iq": "work", "subquestion": "What has the team said about delays, and what did we already decide?" },
    { "iq": "fabric", "subquestion": "Which priority orders are at risk right now, and on which shipments?" },
    { "iq": "foundry", "subquestion": "What do our policies and agreements say about expediting and customer credits?" },
    { "iq": "web", "subquestion": "Is anything happening outside the company that explains the slip?" }
  ],
  "evidence": {
    "work": [
      {
        "id": "W1", "kind": "mail", "icon": "m365-mail",
        "title": "Carrier slip: 3 days on the northern lane",
        "snippet": "A customs hold at the port pushed estimated arrival on lane N-7 back by three days. Re-promise dates are needed by Thursday.",
        "meta": "Mail - Priya Raman, Logistics Lead - Tue 09:12",
        "cite": "[W1]"
      },
      {
        "id": "W2", "kind": "meeting", "icon": "m365-calendar",
        "title": "Weekly operations review: pause new orders for Region North",
        "snippet": "Decision recorded: pause new orders for Region North until the backlog clears. Revisit on Friday.",
        "meta": "Meeting - Mon 14:00",
        "cite": "[W2]"
      },
      {
        "id": "W3", "kind": "file", "icon": "m365-files",
        "title": "Customer commitments tracker",
        "snippet": "Lists 14 priority commitments with promised dates. Tier-1 customers are flagged.",
        "meta": "Spreadsheet - updated yesterday",
        "cite": "[W3]"
      },
      {
        "id": "W4", "kind": "people", "icon": "m365-people",
        "title": "People to loop in",
        "snippet": "Priya Raman (Logistics Lead) and Marcus Chen (Finance Partner) worked on the last three similar escalations.",
        "meta": "People - from recent collaboration",
        "cite": "[W4]"
      }
    ],
    "fabric": {
      "graph": {
        "label": "Ontology (preview)",
        "nodes": [
          { "id": "customer", "label": "Customer", "x": 58, "y": 48 },
          { "id": "order", "label": "Order", "x": 208, "y": 48, "value": "14 at risk" },
          { "id": "shipment", "label": "Shipment", "x": 358, "y": 48, "value": "+3 days" },
          { "id": "carrier", "label": "Carrier", "x": 283, "y": 150 },
          { "id": "port", "label": "Port", "x": 433, "y": 150 }
        ],
        "edges": [
          { "from": "customer", "to": "order", "label": "places" },
          { "from": "order", "to": "shipment", "label": "fulfilled by" },
          { "from": "shipment", "to": "carrier", "label": "moved by" },
          { "from": "shipment", "to": "port", "label": "routed via" }
        ]
      },
      "rule": {
        "id": "R1",
        "title": "Business rule, in natural language",
        "text": "A priority order is at risk when the estimated arrival is later than the promised date.",
        "meta": "Applied by the agent that uses the ontology",
        "cite": "[R1]"
      },
      "facts": [
        {
          "id": "F1", "kind": "fact", "icon": "fabric-graph",
          "title": "14 priority orders at risk",
          "snippet": "Estimated arrival is later than the promised date for 14 of 62 open priority orders.",
          "meta": "Ontology: Order - live",
          "cite": "[F1]"
        },
        {
          "id": "F2", "kind": "fact", "icon": "fabric-lakehouse",
          "title": "Shipment SH-4471 is +3 days vs promise",
          "snippet": "Arrival moved from Thu 12 to Sun 15 on the Port Alder route, moved by Lakeside Freight.",
          "meta": "Ontology: Shipment - live",
          "cite": "[F2]"
        },
        {
          "id": "F3", "kind": "fact", "icon": "fabric-semantic-model",
          "title": "Region North exposure",
          "snippet": "9 of the 14 at-risk orders route through Port Alder. 5 belong to tier-1 customers.",
          "meta": "Semantic model - refreshed 10 min ago",
          "cite": "[F3]"
        }
      ],
      "action": {
        "id": "A1",
        "label": "Reroute shipment",
        "note": "Governed action - needs approval",
        "gated": true
      }
    },
    "foundry": [
      {
        "id": "K1", "kind": "policy", "icon": "policy",
        "title": "Expedite approval",
        "snippet": "Expedite spend above $5,000 per shipment requires executive sign-off before booking.",
        "meta": "Operations Policy v3, section 4.2",
        "cite": "[K1]"
      },
      {
        "id": "K2", "kind": "agreement", "icon": "file",
        "title": "Carrier agreement: notification clause",
        "snippet": "Delays beyond 48 hours must be notified in writing within one business day. The customer may then request alternate routing.",
        "meta": "Lakeside Freight agreement, clause 9",
        "cite": "[K2]"
      },
      {
        "id": "K3", "kind": "policy", "icon": "policy",
        "title": "Service credit for tier-1 customers",
        "snippet": "Tier-1 customers receive a 5% service credit when a priority order misses its promised date by more than two days.",
        "meta": "Customer Care Policy v2, section 2.1",
        "cite": "[K3]"
      }
    ],
    "web": [
      {
        "id": "N1", "kind": "news", "icon": "web-globe",
        "title": "Port Alder congestion expected to last through the week",
        "snippet": "Vessel waits at Port Alder have doubled as customs inspections back up, according to the harbor authority.",
        "meta": "Harbor Gazette (fictional) - published 2 hours ago",
        "cite": "[N1]"
      },
      {
        "id": "N2", "kind": "news", "icon": "alerts",
        "title": "Storm warning for the northern coastal lane",
        "snippet": "Strong gusts may halt truck and rail transfers for 24 to 36 hours starting Wednesday.",
        "meta": "Coastal Weather Desk (fictional) - published 45 minutes ago",
        "cite": "[N2]"
      }
    ]
  },
  "answer": {
    "summary": "Fourteen priority orders are at risk of missing their promised dates this week. The root cause is a customs hold plus port congestion, and fresh storm reports suggest it will not clear on its own.",
    "points": [
      {
        "text": "14 of 62 priority orders have an estimated arrival later than the promised date. Shipment SH-4471 alone is 3 days late.",
        "cites": ["F1", "F2", "R1"]
      },
      {
        "text": "The slip traces to a customs hold reported by the logistics lead. Port congestion and a coastal storm warning make a quick recovery unlikely.",
        "cites": ["W1", "N1", "N2"]
      },
      {
        "text": "New orders for Region North are already paused. Five at-risk orders belong to tier-1 customers who are eligible for service credits.",
        "cites": ["W2", "F3", "K3"]
      }
    ],
    "actions": [
      {
        "label": "Reroute SH-4471 via the southern port",
        "gated": true,
        "cites": ["F2", "K1"]
      },
      {
        "label": "Send the carrier delay notice and request alternate routing",
        "gated": true,
        "cites": ["K2", "W1"]
      },
      {
        "label": "Offer re-promised dates and service credits to tier-1 customers",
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
    { "iq": "foundry", "text": "Foundry IQ brings policies and agreements as grounded passages with citations, trimmed to the user's permissions when ACLs and the user token are in place." },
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
      "notes": "Set the frame: one business question, four kinds of context. Everything shown is synthetic. Press Next to see the question."
    },
    {
      "id": "ask", "title": "A business question arrives", "view": "ask",
      "caption": "The user asks in plain language. Their identity travels with the request.",
      "notes": "Read the question aloud. Point out that the four lanes are idle: nothing has been fetched yet."
    },
    {
      "id": "plan", "title": "The agent plans", "view": "plan",
      "caption": "The agent splits the question into one sub-question per IQ.",
      "notes": "Each sub-question matches what that IQ is good at. Work IQ: how people work. Fabric IQ: live business state. Foundry IQ: policies. Web IQ: outside world."
    },
    {
      "id": "work", "title": "Work IQ: how people work", "view": "lane", "iq": "work",
      "caption": "Mail, meetings, files and people - limited to what the signed-in user can access.",
      "notes": "Highlight the delegated identity. The agent only sees what this user could open themselves."
    },
    {
      "id": "fabric", "title": "Fabric IQ: the live state of the business", "view": "lane", "iq": "fabric",
      "caption": "An ontology links entities to live data. The rule is plain language; the agent applies it.",
      "notes": "Walk the graph left to right. The rule is written in business language and applied by the agent. The reroute action is governed and needs approval. Ontology is in preview."
    },
    {
      "id": "foundry", "title": "Foundry IQ: policies with citations", "view": "lane", "iq": "foundry",
      "caption": "Agentic retrieval returns grounded passages with citations, trimmed to the user's permissions when ACLs and the user token are in place.",
      "notes": "Each passage carries a citation chip. The end-user identity must be passed through for permission trimming."
    },
    {
      "id": "web", "title": "Web IQ: fresh outside context", "view": "lane", "iq": "web",
      "caption": "Ranked, citation-ready results with timestamps and provenance. Web IQ does not write the answer.",
      "notes": "The publishers here are fictional. Note the timestamps: freshness is the point."
    },
    {
      "id": "answer", "title": "One grounded answer", "view": "answer",
      "caption": "Every point cites its evidence. Every action waits for a human decision.",
      "notes": "Click Approve, Edit or Decline to show the simulation. Nothing is sent or changed."
    },
    {
      "id": "under-the-hood", "title": "Under the hood: two composition patterns", "view": "composition",
      "caption": "Fan out to each IQ, or ask one Foundry IQ knowledge base that reaches the others.",
      "notes": "Both patterns are documented. Be explicit that status varies by surface and that several sources are preview."
    },
    {
      "id": "takeaways", "title": "Takeaways", "view": "takeaways",
      "caption": "One question, four kinds of context, one answer a human can approve.",
      "notes": "Close with one takeaway per IQ and point to the public documentation."
    }
  ]
};
