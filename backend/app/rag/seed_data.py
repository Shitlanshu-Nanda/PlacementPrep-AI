"""Curated common placement study notes and seed ingestion mechanics."""

import os
from typing import Dict, List
from sqlalchemy.orm import Session
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.models.document import Document
from app.rag.vector_store import get_common_collection
from app.utils.logger import logger

SEED_NOTES: Dict[str, Dict[str, str]] = {
    "DSA_Placement_Notes.txt": {
        "title": "Data Structures & Algorithms Comprehensive Revision",
        "content": """# Data Structures & Algorithms (DSA) Placement Revision

## Big-O Complexity & Asymptotic Analysis
- Time Complexity measures the rate of growth of execution time relative to input size N.
- Space Complexity accounts for auxiliary memory plus memory used by input data structures.
- O(1) Constant: Hash table lookup, array index access, stack push/pop.
- O(log N) Logarithmic: Binary search, balanced BST search, divide-and-conquer exponentiation.
- O(N) Linear: Traversing array/linked list, linear search, Kadane's algorithm.
- O(N log N) Linearithmic: Merge sort, quicksort (average), heapsort.
- O(N^2) Quadratic: Bubble sort, selection sort, nested loops over 2D matrix.
- O(2^N) Exponential: Recursive Fibonacci, generating all subsets (power set).

## Arrays, Two Pointers & Sliding Window
- Two Pointers Technique: Used on sorted arrays or palindromes to reduce O(N^2) brute force to O(N).
  - Two Sum II (Sorted): Left pointer at 0, right pointer at N-1. If sum < target, left++; if sum > target, right--; else found.
  - Container with Most Water: Maintain pointers at extremes, compute area (min(height[l], height[r]) * (r - l)), and move pointer with smaller height.
- Sliding Window Technique: For contiguous subarray/substring problems with dynamic or fixed length.
  - Longest Substring Without Repeating Characters: Maintain window [L, R] and a hash map of last seen indices. When duplicate is seen, advance L to last_index + 1. Time complexity: O(N), Space: O(min(N, charset)).
  - Minimum Size Subarray Sum: Expand R until sum >= target, then shrink L while maintaining condition.

## Linked Lists & Fast-Slow Pointers
- Floyd's Cycle Detection Algorithm: Slow moves 1 step, Fast moves 2 steps. If cycle exists, they will collide inside the loop. To find cycle start, reset Slow to head; move both 1 step at a time until they meet.
- In-Place List Reversal: Maintain prev=None, curr=head. In each step: nxt = curr.next; curr.next = prev; prev = curr; curr = nxt. Returns prev.

## Stacks, Queues & Monotonic Data Structures
- Monotonic Stack: Stack maintained in monotonically increasing or decreasing order.
  - Next Greater Element: Traverse right-to-left, popping stack elements <= curr, top of stack is answer, push curr. Time: O(N).
  - Largest Rectangle in Histogram: Monotonic increasing stack storing indices.
- LRU Cache: Combines Doubly Linked List (O(1) node detachment and insertion at head) and Hash Map (O(1) key-to-node lookup).

## Trees & Binary Search Trees
- Binary Tree Traversals:
  - Preorder (Root, Left, Right)
  - Inorder (Left, Root, Right) -> Yields ascending sorted order for Binary Search Trees (BST).
  - Postorder (Left, Right, Root) -> Ideal for bottom-up evaluations and deleting trees.
  - Level Order (BFS using Queue): Computes shortest path and level-by-level processing.
- Lowest Common Ancestor (LCA):
  - In BST: If both nodes < curr, go left; if both > curr, go right; else curr is LCA.
  - In Binary Tree: Postorder traversal returning non-null nodes from subtrees.

## Graph Algorithms
- Breadth-First Search (BFS): Uses Queue, explores neighbor vertices level-by-level. Computes shortest path in unweighted graphs. Time: O(V + E).
- Depth-First Search (DFS): Uses Recursion/Stack, explores down each branch. Used for connected components, topological sorting, cycle detection.
- Dijkstra's Shortest Path Algorithm: Greedy algorithm using min-priority queue (min-heap). Computes shortest path from single source to all vertices with non-negative weights. Time complexity: O((V + E) log V).
- Topological Sorting: Directed Acyclic Graph (DAG) linear ordering.
  - Kahn's Algorithm (BFS with In-degrees): Push vertices with in-degree 0 into queue; decrement neighbor in-degrees upon processing.

## Dynamic Programming (DP)
- DP Principles: Optimal Substructure + Overlapping Subproblems. Approaches: Top-Down (Memoization) vs Bottom-Up (Tabulation).
- 0/1 Knapsack Problem: dp[i][w] = max(dp[i-1][w], val[i-1] + dp[i-1][w - wt[i-1]]). Space can be optimized to 1D array of size W iterating backwards.
- Longest Common Subsequence (LCS): If s1[i-1] == s2[j-1], dp[i][j] = 1 + dp[i-1][j-1]; else max(dp[i-1][j], dp[i][j-1]). Time: O(M * N).
- Kadane's Algorithm: Maximum subarray sum. max_ending_here = max(arr[i], max_ending_here + arr[i]); max_so_far = max(max_so_far, max_ending_here). Time: O(N), Space: O(1).
""",
    },
    "OS_Placement_Notes.txt": {
        "title": "Operating Systems Core Concepts & Interview Essentials",
        "content": """# Operating Systems (OS) Placement Revision

## Processes vs Threads & Context Switching
- Process: An execution instance of a program in memory. Contains independent address space: Text (code), Data (globals), BSS, Heap (dynamic memory), and Stack (function frames).
- Process Control Block (PCB): Kernel data structure containing Process State, Program Counter (PC), CPU registers, memory limits, and list of open files.
- Thread: Lightweight unit of execution within a process. Threads share the same address space, code segment, and heap, but maintain their own Thread Control Block (TCB), Program Counter, registers, and Stack.
- Context Switching: Saving the CPU state (registers, PC) of the currently running process/thread into its PCB/TCB and restoring another. Involves CPU overhead, flushing Translation Lookaside Buffer (TLB) for process switches.

## CPU Scheduling Algorithms
- First-Come, First-Served (FCFS): Non-preemptive, suffers from Convoy Effect (short jobs stuck behind long job).
- Shortest Job First (SJF) / Shortest Remaining Time First (SRTF): Preemptive SJF is SRTF. Provably optimal minimum average waiting time, but susceptible to starvation of long processes.
- Round Robin (RR): Preemptive, assigns each process a fixed time slice (quantum). Tradeoff: If quantum is too large, degrades to FCFS; if too small, high context-switching overhead.
- Multi-Level Feedback Queue (MLFQ): Multiple priority queues with differing time quantums. CPU-bound processes drop to lower priority, I/O-bound processes stay at higher priority.

## Concurrency, Critical Sections & Synchronization
- Race Condition: Situation where the final outcome depends on the non-deterministic interleaving of multiple concurrent executions.
- Critical Section Problem Requirements:
  1. Mutual Exclusion: At most one process in critical section at a time.
  2. Progress: If no process is in critical section, only processes wishing to enter can participate in the decision.
  3. Bounded Waiting: Bound exists on number of times other processes can enter before a requesting process enters.
- Mutex vs Semaphore:
  - Mutex (Mutual Exclusion Lock): Binary locking mechanism with ownership (only lock owner can unlock).
  - Counting Semaphore: Integer counter initialized to N resources. wait() (or P) decrements counter (blocks if <= 0); signal() (or V) increments counter.

## Deadlocks & Coffman Conditions
- A deadlock occurs when a set of processes are permanently blocked because each holds a resource and waits for another resource held by another.
- Four Necessary and Sufficient Coffman Conditions:
  1. Mutual Exclusion: Resources cannot be shared simultaneously.
  2. Hold and Wait: A process holds at least one resource and requests additional ones.
  3. No Preemption: Resources cannot be forcibly revoked; held until voluntary release.
  4. Circular Wait: A closed loop of processes where each waits for a resource held by the next.
- Deadlock Handling Strategies:
  - Prevention: Invalidate at least one Coffman condition (e.g. impose total ordering on all resources).
  - Avoidance: Banker's Algorithm evaluates resource requests against safe states using Max, Allocation, Need matrices.
  - Detection and Recovery: Maintain Resource Allocation Graph (RAG), detect cycles, abort processes or preempt resources.

## Memory Management & Paging
- Logical vs Physical Address: CPU generates logical (virtual) addresses, translated by Memory Management Unit (MMU) into physical hardware addresses.
- Paging: Physical memory divided into fixed-size frames; logical memory divided into equal-sized pages. Eliminates external fragmentation.
- Page Table: Maps logical page numbers (P) to physical frame numbers (F).
- Translation Lookaside Buffer (TLB): High-speed hardware associative cache storing recent page-to-frame translations. Effective Access Time = (TLB Hit Rate * TLB Time) + ((1 - Hit Rate) * (TLB Time + Memory Access Time)).

## Virtual Memory & Page Replacement
- Demand Paging: Pages loaded into physical RAM only when referenced.
- Page Fault: Trap raised when CPU accesses a page whose valid/invalid bit in the page table is set to invalid (page not in RAM). Handled by OS: pause process, locate page on disk swap, find free frame, read page from disk, update page table, resume instruction.
- Thrashing: High paging activity where OS spends more time swapping pages in/out than executing instructions. Caused by sum of process working sets exceeding physical RAM.
- Page Replacement Algorithms:
  - FIFO: Subject to Belady's Anomaly (increasing frame count increases page faults).
  - LRU (Least Recently Used): Replaces page not referenced for the longest duration. Approximated via Clock/Second Chance algorithm.
  - Optimal (OPT / Belady's Min): Replaces page that will not be used for the longest future time (theoretical benchmark).
""",
    },
    "DBMS_Placement_Notes.txt": {
        "title": "Database Management Systems (DBMS) Core Revision",
        "content": """# Database Management Systems (DBMS) Placement Revision

## Relational Model & Database Keys
- Relational Schema: Structure of table defining attribute names and data domains.
- Super Key: Any attribute set that uniquely identifies a row in a relation.
- Candidate Key: Minimal Super Key (no redundant attributes). A table may have multiple candidate keys.
- Primary Key: Candidate key chosen by the database designer as the principal unique identifier. Cannot contain NULL.
- Foreign Key: Attribute in one table referencing the Primary Key of another, enforcing Referential Integrity.

## ACID Properties of Transactions
- Atomicity: "All or Nothing". All operations in a transaction succeed and commit, or all fail and roll back. Implemented using Write-Ahead Logging (WAL) and Undo logs.
- Consistency: Preserves database invariants and integrity constraints before and after execution.
- Isolation: Concurrent transactions execute independently without interfering with one another. Managed by Concurrency Control protocols (Locking, MVCC).
- Durability: Once a transaction commits, its updates persist permanently, even across system crashes or power failures. Implemented via Redo logs and non-volatile storage.

## Database Normalization
- Objective: Eliminate data redundancy, prevent insertion, deletion, and update anomalies.
- First Normal Form (1NF): All attributes contain only atomic (indivisible) values; no repeating groups.
- Second Normal Form (2NF): In 1NF and no non-prime attribute is partially dependent on any candidate key (full functional dependency).
- Third Normal Form (3NF): In 2NF and no non-prime attribute is transitively dependent on any candidate key (if X -> Y and Y -> Z, then X -> Z is eliminated).
- Boyce-Codd Normal Form (BCNF): For every functional dependency X -> Y, X must be a super key. Stricter than 3NF.

## Indexing: B-Trees & B+ Trees
- Index: Auxiliary data structure speeding up record retrieval at the cost of additional storage and write overhead.
- Clustered Index: Determines the physical order of data rows on disk. Only ONE clustered index per table (typically Primary Key).
- Non-Clustered (Secondary) Index: Separate structure containing key values and pointers (RID) to actual data rows. Multiple allowed per table.
- B-Tree: Balanced search tree where keys and data records are stored in both internal and leaf nodes.
- B+ Tree:
  - Only leaf nodes store data/record pointers; internal nodes store only guiding keys.
  - All leaf nodes are linked sequentially as a doubly linked list, enabling fast range queries and sequential scans.
  - Shorter tree height and higher branching factor, minimizing disk I/O.

## Concurrency Control, Isolation Levels & 2PL
- Read Phenomena:
  - Dirty Read: Transaction reads uncommitted modifications made by another transaction.
  - Non-Repeatable Read: Reading the same row twice returns different values because another transaction committed an update in between.
  - Phantom Read: Executing a range query twice returns a different set of rows because another transaction inserted or deleted records.
- ANSI SQL Isolation Levels:
  1. Read Uncommitted: Prevents nothing; dirty reads possible.
  2. Read Committed: Prevents dirty reads; non-repeatable and phantom reads possible.
  3. Repeatable Read: Prevents dirty reads and non-repeatable reads; phantom reads possible (default in MySQL InnoDB).
  4. Serializable: Highest isolation level; prevents all anomalies using range locks or Strict Two-Phase Locking.
- Two-Phase Locking (2PL):
  - Growing Phase: Locks acquired, no locks released.
  - Shrinking Phase: Locks released, no locks acquired.
  - Strict 2PL: All exclusive (X) locks held until transaction commits or aborts; eliminates cascading rollbacks.

## SQL vs NoSQL & CAP Theorem
- SQL: ACID compliant, fixed schemas, structured relations, vertical scaling.
- NoSQL: Flexible schemas, horizontal scaling. Categories: Document (MongoDB), Key-Value (Redis), Columnar (Cassandra), Graph (Neo4j).
- CAP Theorem: A distributed system can guarantee at most TWO of the following three:
  - Consistency: Every read receives the most recent write.
  - Availability: Every non-failing node returns a non-error response.
  - Partition Tolerance: System continues operating despite network message loss or partitioning.
""",
    },
    "CN_Placement_Notes.txt": {
        "title": "Computer Networks (CN) Protocols & Architecture",
        "content": """# Computer Networks (CN) Placement Revision

## OSI 7-Layer Model vs TCP/IP 4-Layer Model
- OSI Reference Model:
  1. Physical: Raw bit transmission over physical medium (cables, radio waves, repeaters, hubs).
  2. Data Link: Framing, physical MAC addressing, error detection (CRC), flow control (switches, bridges).
  3. Network: Logical IP addressing, routing, packet forwarding (routers, ICMP, ARP).
  4. Transport: End-to-end communication, port addressing, segmentation, multiplexing (TCP, UDP).
  5. Session: Session establishment, checkpointing, and termination.
  6. Presentation: Data syntax formatting, encryption/decryption, compression (SSL/TLS, ASCII, JPEG).
  7. Application: User-facing network services and protocols (HTTP, DNS, SMTP, FTP, SSH).
- TCP/IP Protocol Suite:
  1. Network Interface (Data Link + Physical)
  2. Internet (IP, ICMP, ARP)
  3. Transport (TCP, UDP)
  4. Application (HTTP, DNS, SMTP, SSH)

## TCP vs UDP & Transport Layer Mechanics
- TCP (Transmission Control Protocol):
  - Connection-oriented, full-duplex, reliable byte-stream protocol.
  - Guaranteed delivery (acknowledgments, retransmissions), ordered arrival, flow control, and congestion control.
  - Header size: 20 to 60 bytes.
- UDP (User Datagram Protocol):
  - Connectionless, lightweight, unreliable datagram protocol.
  - No connection handshake, no retransmission, low latency. Ideal for DNS queries, video streaming, VoIP, online gaming.
  - Header size: Fixed 8 bytes.

## TCP 3-Way Handshake & 4-Way Connection Teardown
- Connection Establishment (3-Way Handshake):
  1. Client sends SYN (Synchronize sequence number X). Client enters SYN_SENT.
  2. Server replies with SYN-ACK (Synchronize sequence number Y, Acknowledgment X+1). Server enters SYN_RCVD.
  3. Client replies with ACK (Acknowledgment Y+1). Both enter ESTABLISHED state.
- Connection Termination (4-Way Teardown):
  1. Host A sends FIN. Enters FIN_WAIT_1.
  2. Host B replies with ACK. Enters CLOSE_WAIT; Host A enters FIN_WAIT_2.
  3. Host B finishes sending data and sends FIN. Enters LAST_ACK.
  4. Host A replies with ACK and enters TIME_WAIT (waits 2 * MSL - Maximum Segment Lifetime to absorb stray packets). Host B closes.

## TCP Flow & Congestion Control
- Flow Control: Prevents sender from overwhelming receiver's buffer. Uses Sliding Window protocol; receiver advertises Receive Window (rwnd) in every TCP header.
- Congestion Control: Prevents sender from overwhelming intermediate network links.
  - Slow Start: Starts with Congestion Window (cwnd) = 1 MSS; doubles cwnd every RTT (exponential growth) until Slow Start Threshold (ssthresh).
  - Congestion Avoidance: Once cwnd >= ssthresh, increases cwnd linearly (+1 MSS per RTT).
  - Fast Retransmit: On receiving 3 duplicate ACKs for a segment, sender retransmits segment immediately without waiting for retransmission timer.
  - Fast Recovery: Halves ssthresh and adjusts cwnd without dropping back to 1 MSS.

## DNS Resolution & HTTP Evolution
- Domain Name System (DNS): Distributed hierarchical database resolving human-readable domain names to IP addresses.
  - Resolution Steps: Browser cache -> OS resolver cache -> Recursive DNS resolver (ISP) -> Root nameserver (.) -> TLD nameserver (.com) -> Authoritative nameserver (example.com).
- HTTP/1.1: Persistent connections, chunked transfer, but suffers from Head-of-Line (HoL) blocking on single TCP connection.
- HTTP/2: Binary framing, single TCP connection with multiplexed streams, server push, header compression (HPACK).
- HTTP/3: Uses QUIC protocol over UDP instead of TCP. Eliminates transport-layer HoL blocking and supports 0-RTT connection resumption.

## Network Security & HTTPS (SSL/TLS Handshake)
- HTTPS = HTTP over TLS/SSL (runs default on port 443).
- TLS 1.3 Handshake Workflow:
  1. Client sends ClientHello: supported TLS versions, cipher suites, client random, key share.
  2. Server responds with ServerHello: selected cipher suite, server random, digital certificate (public key signed by trusted CA), and server key share.
  3. Client verifies certificate against trusted root CAs.
  4. Both parties compute shared master secret using Diffie-Hellman key exchange.
  5. Symmetric encryption (AES-GCM or ChaCha20) encrypts all subsequent application HTTP data.
""",
    },
    "HR_Behavioral_Notes.txt": {
        "title": "HR & Behavioral Interview Mastery (STAR Framework)",
        "content": """# HR & Behavioral Interview Preparation

## The STAR Method for Behavioral Questions
- Structured framework to articulate impact in competency-based interviews:
  - Situation (15%): Set the stage. Outline the context, project scope, team makeup, and constraints.
  - Task (15%): Clarify your direct responsibility. What challenge or deliverable were you assigned?
  - Action (50%): Deep dive into what YOU specifically did. Emphasize your technical decisions, engineering tradeoffs, leadership, and cross-functional collaboration. Avoid "we did", state "I designed/implemented/negotiated".
  - Result (20%): Share the quantifiable outcome. Metrics (latency reduced by 35%, throughput increased 2x), business impact, code delivery, and key lessons learned.

## "Tell Me About Yourself" (Elevator Pitch)
- Use the Present-Past-Future Model (Target length: 90 - 120 seconds):
  1. Present: Current academic status, major, and primary technical passions (e.g. backend systems, distributed architecture, full-stack engineering).
  2. Past: Key milestone projects, relevant internships, open-source contributions, or leadership in technical clubs with concrete accomplishments.
  3. Future: Why this specific company, engineering mission, and role resonate with your career trajectory and technical growth.

## Addressing Conflict & Differing Opinions in Teams
- Interviewers evaluate emotional intelligence, maturity, and collaborative problem solving.
- Key principles to articulate:
  1. Active Listening: First understand the teammate's perspective and architectural rationale before defending your own.
  2. Data-Driven Decision Making: Move debates away from personal opinion to objective metrics, proof-of-concept prototypes, benchmarks, or documentation.
  3. Team Alignment: Once a consensus or decision is reached, commit fully (disagree and commit) to ensure timely execution.

## Discussing Strengths & Genuine Weaknesses
- Strengths: Anchor strengths to evidence. If mentioning problem solving, cite algorithmic competitions or system debugging under pressure.
- Weaknesses: Pick a genuine technical or workflow habit, demonstrate self-awareness, and explain the deliberate corrective system you have established.
  - Good Example: "Early on, I spent excessive time trying to prematurely optimize code before validating core functionality. I learned to adopt test-driven development and MVP milestones, profiling with metrics before refactoring."
  - Avoid Cliches: Do not say "I am a perfectionist" or "I work too hard".

## Why Should We Hire You?
- Synthesize three pillars:
  1. Technical competence directly matching the job requirements.
  2. High learning agility and grit to rapidly master new tech stacks.
  3. Ownership mindset and proactive team communication.

## Thoughtful Questions to Ask the Interviewer
- Demonstrates genuine interest and critical thinking:
  1. "What does the typical engineering deployment and CI/CD workflow look like on the team?"
  2. "What is the biggest technical challenge or architectural refactor your team is tackling this quarter?"
  3. "How does the organization support mentorship and continuous learning for early-career software engineers?"
""",
    },
}


def seed_placement_knowledge(db: Session, force: bool = False) -> int:
    """
    Seed verified placement study notes (DSA, OS, DBMS, CN, HR) into both
    the relational database (Document table) and the ChromaDB common_documents collection.
    Idempotent: skips seeding if documents already exist, unless force=True.
    """
    col = get_common_collection()
    existing_count = col.count()
    db_count = db.query(Document).filter(Document.source_type == "common").count()

    if db_count >= len(SEED_NOTES) and existing_count > 0 and not force:
        logger.info(f"Placement library already seeded with {existing_count} chunks and {db_count} database documents. Skipping.")
        return existing_count

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE,
        chunk_overlap=settings.RAG_CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    total_chunks_added = 0
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    common_dir = os.path.join(settings.UPLOAD_DIR, "common")
    os.makedirs(common_dir, exist_ok=True)

    for filename, note_data in SEED_NOTES.items():
        file_path = os.path.join(common_dir, filename)
        content = note_data["content"].strip()
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        file_size = len(content.encode("utf-8"))
        doc_id = f"common_{filename.split('.')[0].lower()}"

        # Register in Relational DB
        db_doc = db.query(Document).filter(Document.id == doc_id).first()
        if not db_doc:
            db_doc = Document(
                id=doc_id,
                user_id=None,
                filename=filename,
                file_path=file_path,
                file_size=file_size,
                file_type=".txt",
                source_type="common",
                total_pages=1,
                chunk_count=0,
                is_processed=True,
            )
            db.add(db_doc)

        # Chunk content
        raw_sections = content.split("\n## ")
        chunk_texts: List[str] = []
        chunk_metas: List[Dict] = []
        chunk_ids: List[str] = []

        for s_idx, sec in enumerate(raw_sections):
            lines = sec.strip().split("\n")
            header = lines[0].replace("#", "").strip() if lines else f"Topic {s_idx + 1}"
            sec_text = "\n".join(lines[1:]) if len(lines) > 1 else sec
            split_pieces = splitter.split_text(sec_text)

            for c_idx, piece in enumerate(split_pieces):
                cid = f"{doc_id}_s{s_idx + 1}_c{c_idx}"
                meta = {
                    "filename": filename,
                    "page": f"Section: {header[:40]}",
                    "user_id": "system",
                    "source_type": "common",
                    "doc_id": doc_id,
                    "chunk_index": len(chunk_ids),
                }
                chunk_ids.append(cid)
                chunk_texts.append(piece)
                chunk_metas.append(meta)

        if chunk_ids:
            if existing_count == 0 or force:
                col.add(ids=chunk_ids, documents=chunk_texts, metadatas=chunk_metas)
            total_chunks_added += len(chunk_ids)
            db_doc.chunk_count = len(chunk_ids)
            db_doc.is_processed = True

    db.commit()
    logger.info(f"Successfully seeded common placement library with {total_chunks_added} chunks across 5 core topics.")
    return total_chunks_added
