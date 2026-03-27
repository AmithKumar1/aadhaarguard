# AadhaarGuard Architecture

## System Overview

```mermaid
flowchart TB
    subgraph User_Layer["User Layer"]
        A[User's Computer]
        B[System Tray Icon]
        C[Setup Wizard]
    end
    
    subgraph Core_Layer["Core Layer"]
        D[Scheduler<br/>Every 30 min]
        E[Config Manager<br/>AES-256 Encrypted]
        F[History Store<br/>SQLCipher DB]
    end
    
    subgraph Scraper_Layer["Scraper Layer"]
        G[UIDAI Scraper<br/>Playwright]
        H[IT Portal Scraper<br/>Playwright]
        I[OTP Handler<br/>User Input]
    end
    
    subgraph Alert_Layer["Alert Layer"]
        J[Desktop Toast]
        K[Telegram Bot]
        L[WhatsApp Sidecar]
        M[Email SMTP]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
    D --> G
    D --> H
    G --> I
    H --> I
    G --> F
    H --> F
    F --> J
    F --> K
    F --> L
    F --> M
    
    style User_Layer fill:#e1f5ff
    style Core_Layer fill:#fff4e1
    style Scraper_Layer fill:#f0e1ff
    style Alert_Layer fill:#e1ffe1
```

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Tray as Tray App
    participant Sched as Scheduler
    participant UIDAI as UIDAI Portal
    participant DB as Local DB
    participant Alert as Notifiers
    
    User->>Tray: Launch App
    Tray->>User: Enter PIN
    User->>Tray: PIN Entered
    Tray->>Sched: Start Background Jobs
    
    loop Every 30 minutes
        Sched->>UIDAI: Request Auth History
        UIDAI->>User: Send OTP to Mobile
        User->>Sched: Enter OTP
        Sched->>UIDAI: Submit OTP
        UIDAI->>Sched: Return History
        
        Sched->>DB: Check for New Records
        DB-->>Sched: Known Hashes
        
        alt New Activity Found
            Sched->>DB: Save New Records
            Sched->>Alert: Dispatch Alerts
            Alert->>User: WhatsApp/Telegram/Desktop
        else No New Activity
            Sched->>Sched: Wait for Next Cycle
        end
    end
```

## Security Architecture

```mermaid
flowchart LR
    subgraph Memory["In-Memory (Runtime)"]
        A[Aadhaar Number<br/>Plaintext]
        B[OTP/Password<br/>Temporary]
    end
    
    subgraph Encrypted["Encrypted Storage"]
        C[config.enc<br/>AES-256 Fernet]
        D[aadhaarguard.db<br/>SQLCipher]
    end
    
    subgraph Hardware["Hardware Bound"]
        E[System UUID]
        F[User PIN]
    end
    
    E --> G[PBKDF2<br/>480k iterations]
    F --> G
    G --> H[Encryption Key]
    H --> C
    H --> D
    
    A -.->|Never Stored| C
    B -.->|Never Logged| D
    
    style Memory fill:#ffe1e1
    style Encrypted fill:#e1ffe1
    style Hardware fill:#e1e1ff
```

## Alert Flow

```mermaid
flowchart TD
    A[New Auth Detected] --> B{Fingerprint Check}
    B -->|New Hash| C[Save to DB]
    B -->|Known Hash| Z[Skip - Already Alerted]
    
    C --> D{Enabled Channels}
    D -->|Desktop| E[plyer Toast]
    D -->|Telegram| F[Bot API]
    D -->|WhatsApp| G[whatsapp-web.js]
    D -->|Email| H[SMTP Gmail]
    
    E --> I[User Notified]
    F --> I
    G --> I
    H --> I
    
    style A fill:#ff6b6b
    style I fill:#51cf66
    style Z fill:#ffd43b
```
