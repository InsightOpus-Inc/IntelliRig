# Data ownership

<!-- A template: rig classify --adopt copies it to rig/data-ownership.md. Fill in what this project stores. -->

What this project stores, whose it is, and what happens to it when a person
leaves or joins. The stores and their bins are in `rig/classification.json`;
this page is how a person decides a bin and what each one means.

## The bins

| bin | what it holds | when a person leaves | consent |
|---|---|---|---|
| institution | work the institution paid for or produced in its business; authorship attributed where it matters | stays, reassigned; attribution frozen | not applicable |
| shared-by-consent | something a person authored on their own account that the institution keeps a copy of because they agreed | the person's live copy leaves; a frozen snapshot stays only with consent given in the system | in the system only, to a version of an agreement |
| personal | the person's own: preferences, notes, account | removed | not needed |
| never-transferable | what a system learned about how a person decides | removed; never copied, with or without consent | none |
| unclassified | a store nobody has classified | not permitted: classify first | the owner decides |

These are the paper's six classes, grouped: `institution` holds Institutional
and Attributed-Institutional data, and each other bin is one class.

## Deciding the bin of a new store

1. Did the institution pay for it, or is it produced in the course of its
   business? Then `institution`.
2. Did a person author it on their own account, a method or a way of working,
   that the institution wants to keep? Then `shared-by-consent`, and the
   institution keeps a copy only with their consent.
3. Is it what the system has learned about how a person decides? Then
   `never-transferable`.
4. Is it the person's own? Then `personal`.
5. Otherwise, or when unsure: `unclassified`, and ask the owner. Never put a
   store in `institution` because nothing else fitted.

## When a person leaves

- `institution`: reassigned to someone who stays.
- `shared-by-consent`: their live copy goes; a snapshot stays only where they
  consented.
- `personal` and `never-transferable`: removed. Prove it by searching every
  store for the person's identifiers, not by counting rows.

## When a person joins

Nothing of their previous employer's comes with them except what they
authored and chose to bring, which enters as theirs.

## Common misclassifications

- A model or profile of one person's choices put in `institution` because the
  institution's system computed it. It is `never-transferable`.
- A person's method put in `institution` because they wrote it at work. If it
  is theirs, it is `shared-by-consent`.
- A new store put in `institution` by default. The default is `unclassified`.

## Changing a store's bin

Moving a store between bins changes whose the data is. It is a constitutional
change, not a fix: the owner rules on it (`rig rule`), and the store's entry
names that ruling (`"ruled": "<id>"`).
