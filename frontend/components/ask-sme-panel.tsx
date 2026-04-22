"use client";

import { useEffect, useRef, useState } from "react";

import { askAgent } from "@/lib/api";
import type { Agent, AskAgentResponse, Region, Topic } from "@/lib/types";

declare global {
  interface Window {
    webkitSpeechRecognition?: new () => SpeechRecognition;
    SpeechRecognition?: new () => SpeechRecognition;
  }
}

interface SpeechRecognition extends EventTarget {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;
  onerror: ((event: Event) => void) | null;
  onend: (() => void) | null;
  start(): void;
  stop(): void;
}

interface SpeechRecognitionEvent extends Event {
  results: SpeechRecognitionResultList;
}

interface SpeechRecognitionResultList {
  [index: number]: SpeechRecognitionResult;
  length: number;
}

interface SpeechRecognitionResult {
  [index: number]: SpeechRecognitionAlternative;
  isFinal: boolean;
  length: number;
}

interface SpeechRecognitionAlternative {
  transcript: string;
}

type AskSmePanelProps = {
  agents: Agent[];
  region: Region;
  topic: Topic;
  briefingText: string;
};

export function AskSmePanel({ agents, region, topic, briefingText }: AskSmePanelProps) {
  const [selectedAgent, setSelectedAgent] = useState("");
  const [prompt, setPrompt] = useState("What are the biggest second-order risks in today’s security briefing?");
  const [response, setResponse] = useState<AskAgentResponse | null>(null);
  const [isAsking, setIsAsking] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);
  const [micSupported, setMicSupported] = useState(false);
  const recognitionRef = useRef<SpeechRecognition | null>(null);

  useEffect(() => {
    if (!selectedAgent) {
      setSelectedAgent(agents.find((agent) => agent.role === "specialist")?.id ?? "");
    }
  }, [agents, selectedAgent]);

  useEffect(() => {
    const recognitionCtor = typeof window !== "undefined" ? window.SpeechRecognition ?? window.webkitSpeechRecognition : undefined;
    setSpeechSupported(typeof window !== "undefined" && "speechSynthesis" in window);
    setMicSupported(Boolean(recognitionCtor));

    if (!recognitionCtor) {
      recognitionRef.current = null;
      return;
    }

    const recognition = new recognitionCtor();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "en-GB";
    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript ?? "";
      if (transcript) {
        setPrompt(transcript);
      }
    };
    recognition.onerror = () => {
      setIsListening(false);
    };
    recognition.onend = () => {
      setIsListening(false);
    };
    recognitionRef.current = recognition;
  }, []);

  function speak(text: string) {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-GB";
    utterance.rate = 1;
    utterance.pitch = 1;
    window.speechSynthesis.speak(utterance);
  }

  async function handleAsk() {
    setIsAsking(true);
    const nextResponse = await askAgent(prompt, {
      agentId: selectedAgent || null,
      region,
      topic,
    });
    setResponse(nextResponse);
    setIsAsking(false);
  }

  function handleListen() {
    if (!recognitionRef.current || isListening) {
      return;
    }
    setIsListening(true);
    recognitionRef.current.start();
  }

  return (
    <section className="insight-panel">
      <div className="panel-header compact">
        <div>
          <p className="panel-kicker">Ask the SME agent</p>
          <h2>Frame a deeper question</h2>
        </div>
      </div>

      <label className="field-label" htmlFor="agent-selector">
        Specialist
      </label>
      <select
        id="agent-selector"
        className="select-input"
        value={selectedAgent}
        onChange={(event) => setSelectedAgent(event.target.value)}
      >
        {agents
          .filter((agent) => agent.role === "specialist")
          .map((agent) => (
            <option key={agent.id} value={agent.id}>
              {agent.name}
            </option>
          ))}
      </select>

      <label className="field-label" htmlFor="sme-prompt">
        Prompt
      </label>
      <textarea
        id="sme-prompt"
        className="textarea-input"
        value={prompt}
        onChange={(event) => setPrompt(event.target.value)}
        rows={5}
      />

      <div className="voice-actions">
        <button type="button" className="primary-button" onClick={handleAsk} disabled={isAsking}>
          {isAsking ? "Thinking..." : "Ask Javis"}
        </button>
        <button
          type="button"
          className="secondary-button"
          onClick={() => speak(briefingText)}
          disabled={!speechSupported}
        >
          Read briefing aloud
        </button>
        <button
          type="button"
          className="secondary-button"
          onClick={handleListen}
          disabled={!micSupported || isListening}
        >
          {isListening ? "Listening..." : "Use microphone"}
        </button>
      </div>

      {response ? (
        <div className="insight-block voice-response-block">
          <p className="meta-label">{response.agent_name}</p>
          <p>{response.answer}</p>
          <button type="button" className="inline-link-button" onClick={() => speak(response.answer)}>
            Read answer aloud
          </button>
          <p className="response-follow-up">{response.suggested_follow_up}</p>
        </div>
      ) : null}

      <div className="insight-block">
        <p className="meta-label">Suggested use</p>
        <p>Use this area for follow-up analysis, spoken questions, and narrated briefing playback.</p>
      </div>
    </section>
  );
}
