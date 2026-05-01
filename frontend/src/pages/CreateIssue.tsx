import { useState } from "react";
import { useParams } from "react-router-dom";
import { InputField } from "../components/InputField";
import { SelectField } from "../components/SelectField";
import { TextareaField } from "../components/TextareaField";
import { createIssue } from "../lib/api";

/**
 * CreateIssue Page
 *
 * Allows users to create a new issue in a project.
 */
export function CreateIssue() {
  const { projectId } = useParams();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [type, setType] = useState("TASK");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();

    await createIssue(projectId!, {
      title,
      description,
      issue_type: type,
      reporter_id: "1",
      reporter_name: "Anushka",
    });

    alert("Issue Created");
  }

  return (
    <div className="p-6">
      <h1>Create Issue</h1>

      <form onSubmit={handleSubmit}>
        <InputField label="Title" value={title} onChange={(e) => setTitle(e.target.value)} />

        <TextareaField
          label="Description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />

        <SelectField label="Type" value={type} onChange={(e) => setType(e.target.value)}>
          <option value="TASK">Task</option>
          <option value="BUG">Bug</option>
        </SelectField>

        <button type="submit">Create</button>
      </form>
    </div>
  );
}
