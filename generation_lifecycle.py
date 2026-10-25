
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from threading import Event
from time import perf_counter
from uuid import uuid4

class GenerationStatus(str, Enum):
    PREPARING='preparing'; GENERATING='generating'; COMPLETED='completed'; CANCELLED='cancelled'; FAILED='failed'

@dataclass
class GenerationSession:
    conversation_id:int
    provider:str
    model:str
    request_id:str=field(default_factory=lambda:uuid4().hex)
    status:GenerationStatus=GenerationStatus.PREPARING
    started_at:float=field(default_factory=perf_counter)
    partial:str=''
    first_token_at:float|None=None
    cancel_event:Event=field(default_factory=Event,repr=False)
    persisted:bool=False
    def append(self,text:str)->bool:
        if self.status in {GenerationStatus.COMPLETED,GenerationStatus.CANCELLED,GenerationStatus.FAILED} or self.cancel_event.is_set(): return False
        if text and self.first_token_at is None:self.first_token_at=perf_counter()
        self.status=GenerationStatus.GENERATING;self.partial+=text;return True
    def cancel(self):self.cancel_event.set();self.status=GenerationStatus.CANCELLED
    def complete(self):
        if self.status not in {GenerationStatus.CANCELLED,GenerationStatus.FAILED}:self.status=GenerationStatus.COMPLETED
    def fail(self):self.status=GenerationStatus.FAILED

def is_active(session,request_id,conversation_id):
    return bool(session and session.request_id==request_id and session.conversation_id==conversation_id and session.status in {GenerationStatus.PREPARING,GenerationStatus.GENERATING})

def claim_persistence(session):
    if session.persisted:return False
    session.persisted=True;return True
