"use client";

import { useState, useMemo } from "react";
import { QuizQuestion } from "../types";
import {
  PlusIcon,
  SearchIcon,
  PencilIcon,
  TrashIcon,
} from "./AdminIcons";
import {
  FilterDropdown,
  PaginationFooter,
  SortDropdown,
  sortItems,
  type SortOption,
  type DropdownOption,
} from "./Shared";

interface SoalViewProps {
  questions: QuizQuestion[];
  onEditQuestion: (q: QuizQuestion) => void;
  onCreateQuestion: () => void;
  onDeleteQuestion: (id: string) => void;
}

const TOPIC_FILTER_OPTIONS: DropdownOption[] = [
  { value: "all", label: "Semua Kategori" },
  { value: "PP", label: "PP" },
  { value: "ASB", label: "ASB" },
  { value: "KR", label: "KR" },
  { value: "KK", label: "KK" },
];

const TYPE_FILTER_OPTIONS: DropdownOption[] = [
  { value: "all", label: "Semua Tipe" },
  { value: "Pilihan bergambar", label: "Pilihan bergambar" },
  { value: "Pilihan ganda", label: "Pilihan ganda" },
  { value: "Benar / salah", label: "Benar / salah" },
  { value: "Urutkan", label: "Urutkan" },
  { value: "Cocokkan", label: "Cocokkan" },
];

export default function SoalView({
  questions,
  onEditQuestion,
  onCreateQuestion,
  onDeleteQuestion,
}: SoalViewProps) {
  const [search, setSearch] = useState("");
  const [topicFilter, setTopicFilter] = useState<string | null>(null);
  const [typeFilter, setTypeFilter] = useState<string | null>(null);
  const [sort, setSort] = useState<SortOption | null>(null);
  const [currentPage, setCurrentPage] = useState<number>(1);

  const filteredQuestions = useMemo(() => {
    const activeTopic = topicFilter ?? "all";
    const activeType = typeFilter ?? "all";
    const filtered = questions.filter((q) => {
      const matchSearch = q.question
        .toLowerCase()
        .includes(search.toLowerCase());
      const matchTopic = activeTopic === "all" || q.topic === activeTopic;
      const matchType = activeType === "all" || q.type === activeType;
      return matchSearch && matchTopic && matchType;
    });
    return sortItems(filtered, sort ?? "newest", (q) => q.question);
  }, [questions, search, topicFilter, typeFilter, sort]);

  const pageCount = Math.max(1, Math.ceil(filteredQuestions.length / 10));
  const page = Math.min(currentPage, pageCount);
  const pageItems = filteredQuestions.slice((page - 1) * 10, page * 10);

  return (
    <div className="space-y-4">
      {/* Blue Hero Banner with Tactile Bottom Border */}
      <div className="bg-admin-sky border-b-[4px] border-admin-sky-edge rounded-[20px] px-5 py-4 md:px-7 md:py-5 flex items-center justify-between gap-3">
        <div>
          <h1 className="text-[22px] md:text-[26px] font-black text-navy tracking-tight leading-tight">
            Soal
          </h1>
          <p className="text-xs md:text-[13px] font-bold text-navy/90 mt-0.5">
            Tambah, ubah, dan hapus soal
          </p>
        </div>

        <button
          type="button"
          onClick={onCreateQuestion}
          className="shrink-0 bg-white hover:bg-slate-50 text-navy font-extrabold text-xs md:text-[13px] px-3.5 py-2 md:px-4 md:py-2.5 rounded-[14px] border-[1.5px] border-navy border-b-[3px] inline-flex items-center gap-1.5 transition-transform active:translate-y-0.5 cursor-pointer"
        >
          <PlusIcon className="w-4 h-4" />
          <span>Tambah soal</span>
        </button>
      </div>

      {/* Main Content Card */}
      <div className="bg-white dark:bg-slate-900 rounded-[20px] border-[1.5px] border-edge border-b-[3px] dark:border-slate-800 p-4 md:p-6">
        {/* Search & Clean Tactile Filters */}
        <div className="flex flex-col lg:flex-row gap-2.5 md:gap-3 mb-5">
          <div className="relative flex-1">
            <span className="absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none">
              <SearchIcon className="w-4 h-4 text-slate-muted" />
            </span>
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setCurrentPage(1);
              }}
              placeholder="Cari pertanyaan..."
              className="w-full h-11 pl-10 pr-4 rounded-[14px] border-[1.5px] border-navy dark:border-slate-600 bg-white dark:bg-slate-800 text-[13px] font-semibold text-navy dark:text-white placeholder:text-slate-faint focus:outline-none focus:ring-2 focus:ring-admin-sky/30"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 lg:flex gap-2.5 md:gap-3">
            <SortDropdown
              value={sort}
              onChange={(v) => {
                setSort(v);
                setCurrentPage(1);
              }}
            />

            <FilterDropdown
              title="Kategori Soal"
              value={topicFilter}
              options={TOPIC_FILTER_OPTIONS}
              onChange={(v) => {
                setTopicFilter(v);
                setCurrentPage(1);
              }}
            />

            <FilterDropdown
              title="Tipe Soal"
              value={typeFilter}
              options={TYPE_FILTER_OPTIONS}
              onChange={(v) => {
                setTypeFilter(v);
                setCurrentPage(1);
              }}
            />
          </div>
        </div>

        {/* DESKTOP TABLE VIEW */}
        <div className="hidden md:block overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-edge-soft dark:border-slate-800 text-[11px] font-extrabold uppercase tracking-wider text-slate-faint">
                <th className="pb-3 pr-3 w-12">NO</th>
                <th className="pb-3 px-3">PERTANYAAN</th>
                <th className="pb-3 px-3">KATEGORI</th>
                <th className="pb-3 px-3">TIPE</th>
                <th className="pb-3 px-3">LEVEL</th>
                <th className="pb-3 pl-4 text-right">AKSI</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-edge-soft dark:divide-slate-800 text-[13px]">
              {pageItems.map((item) => (
                <tr
                  key={item.id}
                  className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition-colors"
                >
                  <td className="py-3.5 pr-3 font-extrabold text-slate-muted">
                    {item.number}
                  </td>

                  <td className="py-3.5 px-3 font-extrabold text-navy dark:text-slate-100">
                    {item.question}
                  </td>

                  <td className="py-3.5 px-3">
                    <span className="inline-block bg-red-strong text-white text-[10px] font-extrabold uppercase tracking-wider px-2.5 py-0.5 rounded-full">
                      {item.topic}
                    </span>
                  </td>

                  <td className="py-3.5 px-3 font-semibold text-slate-ink dark:text-slate-300">
                    {item.type}
                  </td>

                  <td className="py-3.5 px-3 font-semibold text-slate-ink dark:text-slate-300">
                    {item.level}
                  </td>

                  <td className="py-3.5 pl-4 text-right">
                    <div className="inline-flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => onEditQuestion(item)}
                        title="Ubah soal"
                        className="w-8 h-8 rounded-[10px] border border-edge dark:border-slate-700 bg-white dark:bg-slate-800 hover:bg-slate-50 text-slate-ink dark:text-slate-300 flex items-center justify-center transition-colors cursor-pointer"
                      >
                        <PencilIcon className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => onDeleteQuestion(item.id)}
                        title="Hapus soal"
                        className="w-8 h-8 rounded-[10px] border border-edge dark:border-slate-700 bg-white dark:bg-slate-800 hover:bg-red-tint text-red-strong flex items-center justify-center transition-colors cursor-pointer"
                      >
                        <TrashIcon className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* MOBILE CARD LIST VIEW */}
        <div className="md:hidden divide-y divide-edge-soft dark:divide-slate-800">
          {pageItems.map((item) => (
            <div
              key={item.id}
              className="py-3.5 first:pt-1 flex items-center justify-between gap-2.5"
            >
              <div className="flex items-start gap-2.5 min-w-0">
                <span className="text-xs font-extrabold text-slate-muted pt-0.5 w-4 shrink-0">
                  {item.number}
                </span>
                <div className="min-w-0">
                  <p className="font-extrabold text-[14px] text-navy dark:text-white leading-snug">
                    {item.question}
                  </p>
                  <div className="flex flex-wrap items-center gap-1.5 mt-1.5">
                    <span className="inline-block bg-red-strong text-white text-[9px] font-extrabold uppercase tracking-wider px-2 py-0.5 rounded-full">
                      {item.topic}
                    </span>
                    <span className="text-xs font-semibold text-slate-muted">
                      {item.type}, {item.level}
                    </span>
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-1.5 shrink-0">
                <button
                  type="button"
                  onClick={() => onEditQuestion(item)}
                  aria-label="Ubah soal"
                  className="w-8 h-8 rounded-[10px] border border-edge dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-ink flex items-center justify-center"
                >
                  <PencilIcon className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => onDeleteQuestion(item.id)}
                  aria-label="Hapus soal"
                  className="w-8 h-8 rounded-[10px] border border-edge dark:border-slate-700 bg-white dark:bg-slate-800 text-red-strong flex items-center justify-center"
                >
                  <TrashIcon className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          ))}
        </div>

        {/* Empty State */}
        {filteredQuestions.length === 0 && (
          <div className="py-10 text-center text-sm font-bold text-slate-400">
            Soal tidak ditemukan.
          </div>
        )}

        {/* Pagination Footer */}
        <PaginationFooter
          currentPage={currentPage}
          totalItems={filteredQuestions.length}
          itemLabel="soal"
          onPageChange={setCurrentPage}
        />
      </div>
    </div>
  );
}