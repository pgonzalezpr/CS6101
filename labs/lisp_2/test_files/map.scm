(begin
  (define (map function link)
    (if (equal? (length link) 0)
      (list)
      (append (list (function (car link))) (map function (cdr link)))
      )
    )
)