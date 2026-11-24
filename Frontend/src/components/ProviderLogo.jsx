import React from 'react';
import geminiLogo from '../assets/provider_logo/google-gemini-icon.svg';
import openaiLogo from '../assets/provider_logo/openai-icon.svg';
import groqLogo from '../assets/provider_logo/groq-ai-icon.svg';
import openrouterLogo from '../assets/provider_logo/openrouter-color.svg';
import anthropicLogo from '../assets/provider_logo/anthropic.svg';
import ollamaLogo from '../assets/provider_logo/ollama-color.svg';
import huggingfaceLogo from '../assets/provider_logo/huggingface-color.svg';
import mongodbLogo from '../assets/provider_logo/mongodb.svg';
import sqliteLogo from '../assets/provider_logo/sqlite.svg';
import chromadbLogo from '../assets/provider_logo/chromadb.svg';

const LOGO_MAP = {
  gemini: { src: geminiLogo, alt: 'Google Gemini', name: 'Gemini' },
  google: { src: geminiLogo, alt: 'Google Gemini', name: 'Gemini' },
  openai: { src: openaiLogo, alt: 'OpenAI', name: 'OpenAI' },
  chatgpt: { src: openaiLogo, alt: 'OpenAI ChatGPT', name: 'ChatGPT' },
  groq: { src: groqLogo, alt: 'Groq', name: 'Groq' },
  openrouter: { src: openrouterLogo, alt: 'OpenRouter', name: 'OpenRouter' },
  anthropic: { src: anthropicLogo, alt: 'Anthropic Claude', name: 'Anthropic' },
  claude: { src: anthropicLogo, alt: 'Anthropic Claude', name: 'Claude' },
  ollama: { src: ollamaLogo, alt: 'Ollama', name: 'Ollama' },
  huggingface: { src: huggingfaceLogo, alt: 'Hugging Face', name: 'Hugging Face' },
  hf: { src: huggingfaceLogo, alt: 'Hugging Face', name: 'Hugging Face' },
  mongodb: { src: mongodbLogo, alt: 'MongoDB', name: 'MongoDB' },
  sqlite: { src: sqliteLogo, alt: 'SQLite', name: 'SQLite' },
  chromadb: { src: chromadbLogo, alt: 'ChromaDB', name: 'ChromaDB' },
};

/**
 * ProviderLogo
 * Renders verified vector logo for LLM engines and database storage.
 * Automatically handles light and dark theme contrast:
 * - Ollama: uses white inversion on dark backgrounds, slate on light
 * - OpenRouter: high-contrast neon on dark, indigo on light
 * - OpenAI: emerald green / white adaptive
 * - Gemini, Anthropic, Groq, HuggingFace, MongoDB, SQLite, ChromaDB: full brand vectors
 */
export default function ProviderLogo({
  provider = 'gemini',
  className = 'w-5 h-5',
  theme = 'auto', // 'auto' | 'dark' | 'light'
  showBadge = false
}) {
  const normKey = String(provider || '').toLowerCase().trim();
  const meta = LOGO_MAP[normKey] || LOGO_MAP.gemini;

  // Specific theme classes for monochrome / contrast-dependent logos
  let themeStyle = '';
  if (normKey === 'ollama') {
    // In dark themes or auto-dark, invert black Ollama path to bright crisp white
    if (theme === 'dark' || theme === 'auto') {
      themeStyle = 'dark:brightness-0 dark:invert filter brightness-0 invert';
    } else {
      themeStyle = 'brightness-0';
    }
  } else if (normKey === 'openai') {
    // OpenAI looks best as bright white in dark mode or brand emerald in light
    if (theme === 'dark') {
      themeStyle = 'filter brightness-0 invert';
    }
  } else if (normKey === 'openrouter') {
    if (theme === 'light') {
      themeStyle = 'filter hue-rotate-180 brightness-75';
    }
  }

  const imageElem = (
    <img
      src={meta.src}
      alt={meta.alt}
      title={meta.name}
      loading="lazy"
      className={`inline-block object-contain select-none shrink-0 transition-transform duration-200 ${className} ${themeStyle}`}
    />
  );

  if (showBadge) {
    return (
      <div className="inline-flex items-center justify-center p-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 shadow-xs">
        {imageElem}
      </div>
    );
  }

  return imageElem;
}
