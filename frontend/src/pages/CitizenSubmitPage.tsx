import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  Check,
  CheckCircle2,
  Copy,
  FileText,
  Languages,
  Loader2,
  MapPin,
  Mic,
  MicOff,
  Send,
  Sparkles,
} from 'lucide-react';
import { api } from '../api/client';
import type { PetitionCitizenTrack } from '../types';
import { DepartmentBadge, HumanReviewBadge, StatusBadge, UrgencyBadge } from '../components/StatusBadges';

const LOCATION_PRESETS = [
  'T. Nagar, Ward 136, Chennai',
  'Velachery, Ward 179, Chennai',
  'Adyar, Ward 175, Chennai',
  'Anna Nagar, Ward 101, Chennai',
  'Tambaram, Ward 24, Chengalpattu',
  'Mylapore, Ward 125, Chennai',
];

const SAMPLE_PETITIONS = [
  {
    label: 'Water (Critical)',
    lang: 'en',
    loc: 'T. Nagar, Ward 136, Chennai',
    text: 'Sewage water is mixing with the drinking water pipeline in T. Nagar, Ward 136, Chennai. Over 30 households are falling sick with stomach infections since 3 days.',
  },
  {
    label: 'Electricity (Critical)',
    lang: 'en',
    loc: 'Adyar, Ward 175, Chennai',
    text: 'A live 11kV overhead electric wire snapped and fell onto the wet street in Adyar, Ward 175, Chennai. Sparks are flying near houses; immediate power shutoff needed!',
  },
  {
    label: 'Tamil (குடிநீர்)',
    lang: 'ta',
    loc: 'T. Nagar, Ward 136, Chennai',
    text: 'எங்கள் பகுதியில் குடிநீர் குழாயில் கழிவுநீர் கலந்து வருகிறது. உடனடியாக சரிசெய்யவும்.',
  },
  {
    label: 'Hindi (सड़क)',
    lang: 'hi',
    loc: 'Guindy, Ward 170, Chennai',
    text: 'मुख्य सड़क पर बड़ा गड्ढा और जलभराव है, जिससे एम्बुलेंस और वाहन फंस रहे हैं।',
  },
  {
    label: 'Telugu (విద్యుత్)',
    lang: 'te',
    loc: 'Adyar, Ward 175, Chennai',
    text: 'విద్యుత్ స్తంభం వైర్లు తెగి రోడ్డుపై పడ్డాయి, వెంటనే కరెంట్ ఆపివేయండి.',
  },
];

export const CitizenSubmitPage: React.FC = () => {
  const [text, setText] = useState('');
  const [languageHint, setLanguageHint] = useState('auto');
  const [location, setLocation] = useState('');
  const [citizenName, setCitizenName] = useState('');
  const [citizenContact, setCitizenContact] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PetitionCitizenTrack | null>(null);
  const [copied, setCopied] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceNotice, setVoiceNotice] = useState<string | null>(null);

  const handleVoiceToggle = () => {
    const SpeechRecognition =
      (window as unknown as Record<string, unknown>).SpeechRecognition ||
      (window as unknown as Record<string, unknown>).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceNotice('Voice dictation is not supported in this browser. Please type your grievance.');
      return;
    }

    setVoiceNotice(null);
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const recognition = new (SpeechRecognition as any)();
    const langMap: Record<string, string> = {
      ta: 'ta-IN',
      hi: 'hi-IN',
      te: 'te-IN',
      en: 'en-IN',
      auto: 'en-IN',
    };
    recognition.lang = langMap[languageHint] || 'en-IN';
    recognition.interimResults = false;

    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);
    recognition.onerror = () => {
      setListening(false);
      setVoiceNotice('Could not capture voice audio. Check microphone permissions or type directly.');
    };
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    recognition.onresult = (event: any) => {
      const transcript = event.results?.[0]?.[0]?.transcript;
      if (transcript) {
        setText((prev) => (prev ? `${prev.trim()} ${transcript}` : transcript));
      }
    };
    recognition.start();
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (text.trim().length < 10) {
      setError('Please describe your grievance in at least 10 characters.');
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.submitPetition({
        text: text.trim(),
        language_hint: languageHint === 'auto' ? null : languageHint,
        location: location.trim(),
        citizen_name: citizenName.trim() || undefined,
        citizen_contact: citizenContact.trim() || undefined,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to submit petition.');
    } finally {
      setSubmitting(false);
    }
  };

  const copyId = () => {
    if (!result) return;
    navigator.clipboard.writeText(result.petition_id);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-8 border-b border-slate-200 pb-6">
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800">
          <Sparkles className="h-3.5 w-3.5" />
          AI-Assisted Civic Triage &amp; Routing
        </div>
        <h1 className="mt-3 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Submit a Citizen Grievance
        </h1>
        <p className="mt-1.5 max-w-2xl text-sm text-slate-600">
          Submit your civic issue in English, Tamil, Hindi, or Telugu. Our triage engine automatically
          identifies the language, routes it to the responsible department, assesses urgency, and checks for
          similar open complaints in your ward.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Form Column */}
        <div className="lg:col-span-7">
          <form
            onSubmit={handleSubmit}
            className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs"
          >
            <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-slate-900">Grievance Details</h2>
              <div className="flex flex-wrap gap-1.5">
                {SAMPLE_PETITIONS.map((s) => (
                  <button
                    key={s.label}
                    type="button"
                    onClick={() => {
                      setText(s.text);
                      setLocation(s.loc);
                      setLanguageHint(s.lang);
                      setError(null);
                    }}
                    className="rounded-md border border-slate-200 bg-slate-50 px-2 py-1 text-[11px] font-medium text-slate-700 hover:border-emerald-300 hover:bg-emerald-50 hover:text-emerald-800"
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>

            {error && (
              <div className="mb-5 flex items-start gap-2.5 rounded-lg border border-red-200 bg-red-50 p-3.5 text-sm text-red-800">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <div className="space-y-5">
              <div>
                <div className="mb-1.5 flex items-center justify-between">
                  <label htmlFor="grievance-text" className="text-sm font-medium text-slate-800">
                    Complaint Description <span className="text-red-600">*</span>
                  </label>
                  <button
                    type="button"
                    onClick={handleVoiceToggle}
                    className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-xs font-medium transition-colors ${
                      listening
                        ? 'border-red-300 bg-red-50 text-red-700'
                        : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                    }`}
                  >
                    {listening ? <MicOff className="h-3.5 w-3.5" /> : <Mic className="h-3.5 w-3.5" />}
                    {listening ? 'Listening...' : 'Voice Input'}
                  </button>
                </div>
                <textarea
                  id="grievance-text"
                  rows={5}
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Describe the civic problem, how long it has persisted, and any immediate safety or health risks..."
                  className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 placeholder-slate-400 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                  required
                />
                <div className="mt-1 flex items-center justify-between text-xs text-slate-500">
                  <span>{voiceNotice || 'Original complaint text is preserved verbatim for officer review.'}</span>
                  <span>{text.length} / 5000</span>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label htmlFor="language-select" className="mb-1.5 flex items-center gap-1.5 text-sm font-medium text-slate-800">
                    <Languages className="h-4 w-4 text-slate-500" />
                    Language
                  </label>
                  <select
                    id="language-select"
                    value={languageHint}
                    onChange={(e) => setLanguageHint(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                  >
                    <option value="auto">Auto-Detect Language</option>
                    <option value="en">English</option>
                    <option value="ta">Tamil (தமிழ்)</option>
                    <option value="hi">Hindi (हिन्दी)</option>
                    <option value="te">Telugu (తెలుగు)</option>
                  </select>
                </div>

                <div>
                  <label htmlFor="location-input" className="mb-1.5 flex items-center gap-1.5 text-sm font-medium text-slate-800">
                    <MapPin className="h-4 w-4 text-slate-500" />
                    Location / Ward
                  </label>
                  <input
                    id="location-input"
                    type="text"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    placeholder="e.g., T. Nagar, Ward 136, Chennai"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                  />
                </div>
              </div>

              <div className="flex flex-wrap gap-1.5">
                {LOCATION_PRESETS.map((loc) => (
                  <button
                    key={loc}
                    type="button"
                    onClick={() => setLocation(loc)}
                    className="rounded-md bg-slate-100 px-2 py-1 text-[11px] font-medium text-slate-600 hover:bg-slate-200"
                  >
                    {loc.split(',')[0]}
                  </button>
                ))}
              </div>

              <div className="grid grid-cols-1 gap-4 border-t border-slate-100 pt-4 sm:grid-cols-2">
                <div>
                  <label htmlFor="citizen-name" className="mb-1.5 block text-sm font-medium text-slate-800">
                    Your Name <span className="text-xs font-normal text-slate-400">(Optional)</span>
                  </label>
                  <input
                    id="citizen-name"
                    type="text"
                    value={citizenName}
                    onChange={(e) => setCitizenName(e.target.value)}
                    placeholder="e.g., Karthik S."
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                  />
                </div>
                <div>
                  <label htmlFor="citizen-contact" className="mb-1.5 block text-sm font-medium text-slate-800">
                    Email / Phone for Updates <span className="text-xs font-normal text-slate-400">(Optional)</span>
                  </label>
                  <input
                    id="citizen-contact"
                    type="text"
                    value={citizenContact}
                    onChange={(e) => setCitizenContact(e.target.value)}
                    placeholder="e.g., citizen@example.com"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={submitting}
                className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-emerald-900 px-5 py-3 text-sm font-semibold text-white shadow-xs transition-colors hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Analyzing &amp; Routing Petition...
                  </>
                ) : (
                  <>
                    <Send className="h-4 w-4" />
                    Submit Grievance &amp; Get Petition ID
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Result / Trust Panel Column */}
        <div className="lg:col-span-5">
          {result ? (
            <div className="rounded-xl border border-emerald-200 bg-white p-6 shadow-sm">
              <div className="flex items-start justify-between gap-3 border-b border-slate-100 pb-4">
                <div className="flex items-center gap-2.5">
                  <div className="flex h-10 w-10 items-center justify-center rounded-full bg-emerald-100 text-emerald-800">
                    <CheckCircle2 className="h-5 w-5" />
                  </div>
                  <div>
                    <div className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
                      Petition Registered
                    </div>
                    <div className="text-xl font-bold text-slate-900">{result.petition_id}</div>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={copyId}
                  className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                >
                  {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
                  {copied ? 'Copied' : 'Copy ID'}
                </button>
              </div>

              <div className="mt-4 space-y-4 text-sm">
                <div className="flex flex-wrap items-center gap-2">
                  <DepartmentBadge department={result.assigned_department} />
                  <UrgencyBadge urgency={result.final_urgency} />
                  <StatusBadge status={result.status} />
                  {result.needs_human_review && <HumanReviewBadge />}
                </div>

                <div className="rounded-lg bg-slate-50 p-3.5">
                  <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                    AI One-Line Summary
                  </div>
                  <p className="mt-1 font-medium text-slate-900">{result.summary}</p>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div className="rounded-lg border border-slate-200 p-3">
                    <div className="text-slate-500">Detected Language</div>
                    <div className="mt-0.5 font-semibold text-slate-900">
                      {result.language_name} ({Math.round(result.language_confidence * 100)}%)
                    </div>
                  </div>
                  <div className="rounded-lg border border-slate-200 p-3">
                    <div className="text-slate-500">Routing Confidence</div>
                    <div className="mt-0.5 font-semibold text-slate-900">
                      {Math.round(result.department_confidence * 100)}% ({result.model_mode.toUpperCase()})
                    </div>
                  </div>
                </div>

                <div className="rounded-lg border border-slate-200 p-3 text-xs">
                  <div className="font-semibold text-slate-700">Urgency Assessment Reason</div>
                  <p className="mt-1 text-slate-600">{result.urgency_reason}</p>
                </div>

                {result.duplicates.length > 0 && (
                  <div className="rounded-lg border border-amber-200 bg-amber-50/70 p-3.5 text-xs">
                    <div className="font-semibold text-amber-900">
                      Similar Existing Petitions Found ({result.duplicates.length})
                    </div>
                    <p className="mt-0.5 text-amber-800">
                      Clerks will link this with matching neighborhood reports to accelerate resolution:
                    </p>
                    <ul className="mt-2 space-y-1.5">
                      {result.duplicates.slice(0, 3).map((dup) => (
                        <li key={dup.petition_id} className="rounded border border-amber-200 bg-white p-2">
                          <div className="flex items-center justify-between font-semibold text-slate-900">
                            <span>{dup.petition_id}</span>
                            <span className="text-amber-800">{Math.round(dup.adjusted_score * 100)}% match</span>
                          </div>
                          <div className="mt-0.5 text-slate-600">{dup.summary}</div>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                <div className="pt-2">
                  <Link
                    to={`/track/${result.petition_id}`}
                    className="inline-flex w-full items-center justify-center gap-2 rounded-lg border border-emerald-900 bg-white px-4 py-2.5 text-sm font-semibold text-emerald-900 hover:bg-emerald-50"
                  >
                    <span>Track Petition Status Timeline</span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex items-center gap-2 text-base font-semibold text-slate-900">
                <FileText className="h-5 w-5 text-emerald-800" />
                How Your Petition is Processed
              </div>
              <ol className="mt-4 space-y-4 text-sm text-slate-600">
                <li className="flex gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-emerald-900 text-xs font-bold text-white">
                    1
                  </span>
                  <div>
                    <div className="font-semibold text-slate-900">Language &amp; Text Normalization</div>
                    <p className="mt-0.5 text-xs">
                      Supports English, Tamil, Hindi, Telugu, and code-mixed text while preserving your original words.
                    </p>
                  </div>
                </li>
                <li className="flex gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-emerald-900 text-xs font-bold text-white">
                    2
                  </span>
                  <div>
                    <div className="font-semibold text-slate-900">Department &amp; Urgency Triage</div>
                    <p className="mt-0.5 text-xs">
                      Classifies across Water, Roads, Electricity, Sanitation, Health, and Police with an
                      evidence-based urgency reason.
                    </p>
                  </div>
                </li>
                <li className="flex gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-emerald-900 text-xs font-bold text-white">
                    3
                  </span>
                  <div>
                    <div className="font-semibold text-slate-900">Semantic Duplicate Detection</div>
                    <p className="mt-0.5 text-xs">
                      Matches paraphrased complaints in the same ward so recurring civic hazards get escalated faster.
                    </p>
                  </div>
                </li>
                <li className="flex gap-3">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-emerald-900 text-xs font-bold text-white">
                    4
                  </span>
                  <div>
                    <div className="font-semibold text-slate-900">Human Clerk Verification</div>
                    <p className="mt-0.5 text-xs">
                      Critical or low-confidence cases are flagged for mandatory clerk verification before dispatch.
                    </p>
                  </div>
                </li>
              </ol>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
