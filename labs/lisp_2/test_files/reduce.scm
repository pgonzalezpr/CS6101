(begin
  (define (reduce function link val)
    (if (equal? (length link) 0)
      val
      (reduce function (cdr link) (function val (car link)))
      )
    )
  )
