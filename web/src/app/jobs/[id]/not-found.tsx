import Link from "next/link";

export default function JobNotFound() {
  return (
    <div className="space-y-2">
      <p className="text-slate-700">That job does not exist.</p>
      <Link href="/" className="text-sm text-blue-700 hover:underline">
        Back to all jobs
      </Link>
    </div>
  );
}
