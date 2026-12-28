import Chip from './Chip'

/**
 * Searchable multi-select component for subjects.
 * Supports comma-separated entry, multi-word subjects, chips, and custom entries.
 */
import { useState, useCallback } from 'react';

export default function SearchableMultiSelect({
  label,
  suggestions,
  value,
  onChange,
  helper,
  error,
  maxSuggestions = 8,
}) {
  const [inputValue, setInputValue] = useState("");
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [newSubject, setNewSubject] = useState("");

  const items = Array.isArray(value) ? value : [];
  const filteredSuggestions = suggestions.filter(
    (s) => !items.includes(s) && s.toLowerCase().includes(inputValue.toLowerCase())
  );

  const addItem = useCallback((item) => {
    const trimmed = item.trim();
    if (!trimmed || items.includes(trimmed)) return;
    onChange([...items, trimmed]);
  }, [items, onChange]);

  const removeItem = useCallback((itemToRemove) => {
    onChange(items.filter((i) => i !== itemToRemove));
  }, [items, onChange]);

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      if (newSubject.trim()) {
        addItem(newSubject.trim());
        setNewSubject("");
        setInputValue("");
        setShowSuggestions(false);
      } else if (inputValue.trim()) {
        addItem(inputValue.trim());
        setInputValue("");
        setShowSuggestions(false);
      }
    }
    if (e.key === ",") {
      e.preventDefault();
      if (inputValue.trim()) {
        addItem(inputValue.trim());
        setInputValue("");
      }
    }
    if (e.key === "Escape") {
      setShowSuggestions(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    addItem(suggestion);
    setInputValue("");
    setNewSubject("");
    setShowSuggestions(false);
  };

  return (
    <div className="space-y-2">
      <label className="block text-sm font-semibold text-text-main">
        {label}
      </label>
      {helper && <p className="text-xs text-text-secondary">{helper}</p>}
      <div className="relative">
        <div
          className={`w-full min-h-[48px] border rounded-xl px-4 py-2 flex flex-wrap gap-2 items-center transition-all duration-200 focus-within:border-teal-primary focus-within:ring-2 focus-within:ring-teal-accent focus-within:outline-none ${error ? "border-red-500" : "border-border"} bg-white`}
          onClick={() => setShowSuggestions(true)}
        >
          {items.map((item) => (
            <Chip key={item} label={item} onRemove={() => removeItem(item)} selected />
          ))}
          <input
            type="text"
            value={newSubject}
            onChange={(e) => {
              setNewSubject(e.target.value);
              setInputValue(e.target.value);
            }}
            onKeyDown={handleKeyDown}
            placeholder={items.length === 0 ? "Type a subject..." : "Add another subject..."}
            className="bg-transparent border-none outline-none flex-1 min-w-[100px] text-text-main placeholder:text-text-secondary"
            autoComplete="off"
            spellCheck="false"
          />
        </div>
        {showSuggestions && inputValue && (
          <div className="absolute z-10 w-full mt-1 bg-white border border-border rounded-xl shadow-lg max-h-64 overflow-y-auto">
            {filteredSuggestions.slice(0, maxSuggestions).map((s) => (
              <div
                key={s}
                onClick={() => handleSuggestionClick(s)}
                className="px-4 py-2.5 text-sm text-text-main hover:bg-teal-light cursor-pointer transition-colors"
              >
                {s}
              </div>
            ))}
            {filteredSuggestions.length === 0 && (
              <div className="px-4 py-2.5 text-sm text-text-secondary">
                No matching suggestions. Type to create a custom subject.
              </div>
            )}
          </div>
        )}
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
    </div>
  );
}
