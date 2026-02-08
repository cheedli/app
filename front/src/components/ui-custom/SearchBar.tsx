import { useState, useRef, useEffect } from 'react';
import { Search, X, Command } from 'lucide-react';
import { cn } from '@/lib/utils';

interface SearchBarProps {
  placeholder?: string;
  value?: string;
  onChange?: (value: string) => void;
  onFocus?: () => void;
  onBlur?: () => void;
  className?: string;
  showShortcut?: boolean;
}

export function SearchBar({
  placeholder = 'Rechercher...',
  value,
  onChange,
  onFocus,
  onBlur,
  className,
  showShortcut = true,
}: SearchBarProps) {
  const [internalValue, setInternalValue] = useState(value || '');
  const [isFocused, setIsFocused] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const currentValue = value !== undefined ? value : internalValue;

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    setInternalValue(newValue);
    onChange?.(newValue);
  };

  const handleClear = () => {
    setInternalValue('');
    onChange?.('');
    inputRef.current?.focus();
  };

  const handleFocus = () => {
    setIsFocused(true);
    onFocus?.();
  };

  const handleBlur = () => {
    setIsFocused(false);
    onBlur?.();
  };

  // Keyboard shortcut Ctrl+K
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        inputRef.current?.focus();
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div
      className={cn(
        "relative flex items-center",
        className
      )}
    >
      <div className="absolute left-3 text-muted-foreground">
        <Search size={18} />
      </div>
      
      <input
        ref={inputRef}
        type="text"
        value={currentValue}
        onChange={handleChange}
        onFocus={handleFocus}
        onBlur={handleBlur}
        placeholder={placeholder}
        className={cn(
          "w-full pl-10 pr-10 py-2.5 bg-secondary rounded-xl text-sm",
          "placeholder:text-muted-foreground",
          "focus:outline-none focus:ring-2 focus:ring-teal-500/20 focus:bg-card",
          "transition-all duration-200",
          isFocused && "ring-2 ring-teal-500/20 bg-card"
        )}
      />
      
      {currentValue ? (
        <button
          onClick={handleClear}
          className="absolute right-3 text-muted-foreground hover:text-foreground transition-colors"
        >
          <X size={16} />
        </button>
      ) : showShortcut ? (
        <div className="absolute right-3 flex items-center gap-0.5 text-muted-foreground">
          <kbd className="hidden sm:inline-flex items-center justify-center w-5 h-5 text-[10px] font-medium bg-background border border-border rounded">
            <Command size={10} />
          </kbd>
          <kbd className="hidden sm:inline-flex items-center justify-center w-5 h-5 text-[10px] font-medium bg-background border border-border rounded">
            K
          </kbd>
        </div>
      ) : null}
    </div>
  );
}
