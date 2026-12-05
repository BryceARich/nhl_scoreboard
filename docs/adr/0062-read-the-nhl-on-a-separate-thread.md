# 0062. Read the NHL on a separate thread, one read at a time

- **Status:** Proposed
- **Date:** 2026-12-04
- **Issue:** #62

## Context

The main loop called its source in the same loop that draws (ADR 0007). While a read ran, the goal
ticker and the stat rotation stopped, and a board could lose most of its dwell (#46). With team stats
(ADR 0060) a read of 12 games took about 12 s from the Mac. ADR 0007 rejected threads because reads
were rare and short; they no longer are short.

## Decision

- **A thread per read (`BackgroundReader`).** The loop starts a read when one is due, keeps waking
  every 0.1 s, and takes the result once the thread has ended. This replaces ADR 0007's single
  threaded loop; its picker, polling and backoff stand.
- **Handed over whole.** The thread's value is the only thing that crosses: the loop's own copy of
  the games and the poll wait, or the error.
- **Only read threads touch the read side.** The source (`DayScores`, `LiveGames` and its caches,
  `sports_ingest`) and the poll rule are called there, never from two threads at once, so none of
  it has to be thread-safe.
- **A read is stamped when it starts,** as before. The next poll, the retry backoff and `--delay`
  all count from that time.
- **Slow and hung reads.** A read still running after 30 s is logged, then every 30 s. After 300 s
  it is stopped with `Thread#kill` and counts as a failed read, with the backoff counted from then.
  If its thread hasn't ended 30 s after that, the loop raises, so the service restarts the process.
- **Standard library only.**

## Alternatives considered

- **A shorter timeout on each request.** The boards would still freeze for the sum of a read's
  requests, which is long with many games even when each one is quick.
- **One long-lived worker thread with queues.** Stopping a hung read would mean replacing the worker
  and its queues. A read comes every 10 s at the fastest, so starting a thread costs nothing that
  matters.
- **Abandon a hung thread and start another.** Two reads could then run at once on `LiveGames`'
  caches and the gem.
- **Run the reads in another process.** It could always be killed cleanly, but the games and the
  caches would have to cross a pipe, for a case the gem's own timeouts should already prevent.
- **Stamp a read when it finishes.** A delayed board would never show data early, but the delay
  would grow by however long each read took, and vary from read to read.

## Consequences

- The boards are blank until the first read finishes (before, they showed nothing either, since the
  loop hadn't drawn yet). The ticker, stats and rotation carry on through later reads.
- A delayed read can hold data fetched up to one read's length after its stamp, so under `--delay` a
  goal can show that much earlier than the delay asks, as before. A read longer than the delay shows
  when it finishes.
- Ruby runs one thread's Ruby code at a time, so parsing a payload can still hold up a frame a
  little. On the Mac, the longest gap between draws during a 16.7 s read was 0.15 s. The Pi is unmeasured.
- `Thread#kill` can leave a temporary file in the gem's disk cache. The names and final stats
  `LiveGames` had already read are kept, so the next read has less to do.
- A read that would need more than 300 s to succeed, such as many games' stats each timing out,
  is stopped, and the scores wait until a read fits.
