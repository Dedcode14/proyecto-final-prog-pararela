```mermaid
flowchart LR
    M[Main program] -->|copies signals| SHM[(Shared memory)]
    M -->|chunks of 10 signals| TQ[[Task queue]]
    M -->|one None per worker| TQ
    TQ --> W1[Worker 1]
    TQ --> W2[Worker 2]
    TQ --> WN[Worker N]
    SHM -.read only.-> W1
    SHM -.read only.-> W2
    SHM -.read only.-> WN
    W1 --> RQ[[Result queue]]
    W2 --> RQ
    WN --> RQ
    W1 -.lock.-> C((Progress counter))
    W2 -.lock.-> C
    WN -.lock.-> C
    RQ -->|sorted by start index| M
```
