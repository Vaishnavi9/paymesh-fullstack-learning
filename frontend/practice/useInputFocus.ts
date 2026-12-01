import { useRef } from "react";

export default function useInputFocus() {
  const inputRef = useRef<HTMLInputElement | null>(null);

  return inputRef;
}
