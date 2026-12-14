//! Diagnostic builds only. Keep one successful Python append per calling thread.
use std::cell::RefCell;
use std::time::Instant;

type Timings = Vec<(&'static str, u64)>;

struct Sample {
    since: Option<Instant>,
    timings: Timings,
}

thread_local! {
    static SAMPLE: RefCell<Sample> = RefCell::new(Sample {
        since: None,
        timings: Vec::with_capacity(11),
    });
}

pub(crate) struct Append;

impl Append {
    pub(crate) fn start() -> Self {
        SAMPLE.with(|s| {
            let mut sample = s.borrow_mut();
            sample.timings.clear();
            sample.since = Some(Instant::now());
        });
        Self
    }

    pub(crate) fn finish(self) {
        mark("close");
        SAMPLE.with(|s| s.borrow_mut().since = None);
    }
}

impl Drop for Append {
    fn drop(&mut self) {
        // A failed open, conversion or write must not expose a partial sample.
        SAMPLE.with(|s| {
            let mut sample = s.borrow_mut();
            if sample.since.take().is_some() {
                sample.timings.clear();
            }
        });
    }
}

pub(crate) fn mark(stage: &'static str) {
    SAMPLE.with(|s| {
        let mut sample = s.borrow_mut();
        if let Some(start) = sample.since {
            let now = Instant::now();
            sample
                .timings
                .push((stage, (now - start).as_nanos() as u64));
            sample.since = Some(now);
        }
    });
}

pub(crate) fn take() -> Option<Timings> {
    SAMPLE.with(|s| {
        let mut sample = s.borrow_mut();
        if sample.since.is_some() || sample.timings.is_empty() {
            return None;
        }
        Some(sample.timings.drain(..).collect())
    })
}
