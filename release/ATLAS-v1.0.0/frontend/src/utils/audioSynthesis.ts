/**
 * Web Speech API Multimodal Voice Synthesizer for AI Employee Spoken Briefings.
 */

export interface VoicePersonaConfig {
  pitch: number;
  rate: number;
  lang: string;
}

export const PERSONA_VOICE_CONFIGS: Record<string, VoicePersonaConfig> = {
  'Sophia Vance': { pitch: 1.05, rate: 1.0, lang: 'en-US' },
  'Ethan Walker': { pitch: 0.95, rate: 1.05, lang: 'en-US' },
  'Aria Chen': { pitch: 1.1, rate: 0.98, lang: 'en-US' },
  'Marcus Sterling': { pitch: 0.88, rate: 0.95, lang: 'en-US' },
  'Morgan Hayes': { pitch: 1.0, rate: 1.02, lang: 'en-US' },
  'Elena Rostova': { pitch: 1.02, rate: 0.96, lang: 'en-US' },
  'default': { pitch: 1.0, rate: 1.0, lang: 'en-US' },
};

class AudioSynthesisService {
  private isSpeaking: boolean = false;
  private currentUtterance: SpeechSynthesisUtterance | null = null;
  private onEndCallbacks: Set<() => void> = new Set();

  public speak(
    text: string,
    personaName: string = 'default',
    onStart?: () => void,
    onEnd?: () => void
  ): boolean {
    if (!('speechSynthesis' in window)) {
      console.warn('Web Speech API is not supported in this browser.');
      return false;
    }

    // Cancel any active speech
    this.stop();

    const config = PERSONA_VOICE_CONFIGS[personaName] || PERSONA_VOICE_CONFIGS['default'];
    // Clean markdown formatting for smoother spoken speech
    const cleanText = text
      .replace(/[*_#`~]/g, '')
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .replace(/<[^>]+>/g, '');

    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.pitch = config.pitch;
    utterance.rate = config.rate;
    utterance.lang = config.lang;

    utterance.onstart = () => {
      this.isSpeaking = true;
      if (onStart) onStart();
    };

    utterance.onend = () => {
      this.isSpeaking = false;
      this.currentUtterance = null;
      if (onEnd) onEnd();
      this.onEndCallbacks.forEach((cb) => cb());
    };

    utterance.onerror = (e) => {
      console.error('Speech synthesis error:', e);
      this.isSpeaking = false;
      this.currentUtterance = null;
      if (onEnd) onEnd();
    };

    this.currentUtterance = utterance;
    window.speechSynthesis.speak(utterance);
    return true;
  }

  public stop(): void {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    this.isSpeaking = false;
    this.currentUtterance = null;
  }

  public getCurrentUtterance(): SpeechSynthesisUtterance | null {
    return this.currentUtterance;
  }

  public getIsSpeaking(): boolean {
    return this.isSpeaking;
  }
}

export const audioSynthesizer = new AudioSynthesisService();
