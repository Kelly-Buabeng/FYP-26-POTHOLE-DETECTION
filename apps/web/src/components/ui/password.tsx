"use client";
import { useState, type ComponentProps } from "react";
import { Eye, EyeOff } from "lucide-react";
import { Input, IconButton } from "./controls";
export function PasswordInput(props: Omit<ComponentProps<typeof Input>, "type">) {
  const [visible, setVisible] = useState(false);
  const Icon = visible ? EyeOff : Eye;
  return (
    <div className="rw-secret">
      <Input {...props} type={visible ? "text" : "password"} />
      <IconButton
        label={visible ? "Hide password" : "Show password"}
        aria-controls={props.id}
        onClick={() => setVisible(!visible)}
      >
        <Icon size={19} aria-hidden />
      </IconButton>
    </div>
  );
}
