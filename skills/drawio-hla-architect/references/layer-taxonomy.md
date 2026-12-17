# Microservice layer taxonomy

Read this file when deciding which swimlane a service belongs in, or what a tier may and may not do.

Every microservice in the platform belongs to one of four strict architectural layers. Misplacement of responsibilities violates zero-crossing security and audit invariants.

```
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                             CLIENT & INBOUND RAILS                                                    │
│                       Mobile App (iOS/Android)  │  Inbound WebViews  │  Async Webhook Callbacks                       │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ HTTPS / Native JS Bridge
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                       GATEWAY LAYER (SWIMLANE 2)                                                      │
│                     Kong API Gateway (External / Internal, JWT Auth, Device-Fp Plugin)                                │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ Internal HTTP / REST
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                      CHANNEL BFF LAYER (SWIMLANE 3)                                                   │
│                                            bff-mobile-*                                                               │
│                     (Envelope Unwrapping, Session Token Translation, Scoped Tokens for WebViews)                      │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ Internal HTTP / REST
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     ORCHESTRATION LAYER (SWIMLANE 4)                                                  │
│                                            orch-*                                                                     │
│                             (2PC Distributed Saga, Readiness Checks, Kafka Producer)                                  │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ REST
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     DOMAIN CORE LAYER (SWIMLANE 5)                                                    │
│                                            core-*                                                                     │
│                         (Domain State Machines, Business Rules, PostgreSQL DB, Redis Cache)                           │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ REST / mTLS
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                      ADAPTOR LAYER (SWIMLANE 6)                                                       │
│                                        adaptor-* / adapter-*                                                          │
│                             (Strictly Outbound Boundary Protocol Translators)                                         │
└─────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────┘
                                          │ Protocols / mTLS
                                          ▼
┌───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                ENTERPRISE PLATFORMS & CORE BANK (SWIMLANE 7)                                          │
│                             CCD (MDM), DOPA, NDID, eConsent, DCB / TM Vault, Kafka                                    │
└───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```
