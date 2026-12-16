use jagua_rs::Instant;
use sparrow::util::terminator::Terminator;
use std::time::Duration;

pub struct Deadline {
    pub global: Instant,
    pub local: Instant,
}
impl Deadline {
    pub fn until(global: Instant) -> Self {
        Self {
            global,
            local: global,
        }
    }
}
impl Terminator for Deadline {
    fn kill(&self) -> bool {
        Instant::now() >= self.global.min(self.local)
    }
    fn new_timeout(&mut self, timeout: Duration) {
        self.local = (Instant::now() + timeout).min(self.global)
    }
    fn timeout_at(&self) -> Option<Instant> {
        Some(self.local.min(self.global))
    }
}
#[derive(Clone, Copy, Default, Debug)]
pub struct Flags {
    pub motif: bool,
    pub cache: bool,
    pub qmc: bool,
    pub region: bool,
    pub demand: bool,
    pub decompose: bool,
    pub boundary: bool,
    pub select: bool,
    pub snapshot: bool,
}
impl Flags {
    pub fn parse(s: &str) -> Self {
        let mut f = Self::default();
        for x in s.split(',') {
            match x {
                "motif" => f.motif = true,
                "cache" => f.cache = true,
                "qmc" => f.qmc = true,
                "region" => f.region = true,
                "demand" => f.demand = true,
                "decompose" => f.decompose = true,
                "boundary" => f.boundary = true,
                "select" => f.select = true,
                "snapshot" => f.snapshot = true,
                _ => {}
            }
        }
        f
    }
}
